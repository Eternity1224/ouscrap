from fastapi.testclient import TestClient
from app.main import app
from app.dependencies import get_current_user
from app.tests.conftest import TestingSessionLocal
from app.models.user import User
from jose import jwt
from app.config import settings

client = TestClient(app)

EMAIL_A = "user_a@example.com"
EMAIL_B = "user_b@example.com"


def _override_user(user_id: int):
    return {"sub": str(user_id), "id": user_id}


def _clean_db():
    db = TestingSessionLocal()
    try:
        db.query(User).delete()
        db.commit()
    finally:
        db.close()


def test_register_success():
    _clean_db()
    r = client.post("/api/v1/auth/register", json={"email": EMAIL_A, "password": "motdepasse123"})
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["email"] == EMAIL_A
    assert data["is_active"] is True
    assert "id" in data


def test_register_duplicate_email():
    _clean_db()
    client.post("/api/v1/auth/register", json={"email": EMAIL_A, "password": "motdepasse123"})
    r = client.post("/api/v1/auth/register", json={"email": EMAIL_A, "password": "motdepasse123"})
    assert r.status_code == 400, r.text


def test_login_success_returns_jwt():
    _clean_db()
    client.post("/api/v1/auth/register", json={"email": EMAIL_A, "password": "motdepasse123"})
    r = client.post("/api/v1/auth/token", data={"username": EMAIL_A, "password": "motdepasse123"})
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["token_type"] == "bearer"
    assert data["access_token"] != "dev-token"
    payload = jwt.decode(data["access_token"], settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert payload["sub"] == "1"


def test_login_invalid_credentials():
    _clean_db()
    client.post("/api/v1/auth/register", json={"email": EMAIL_A, "password": "motdepasse123"})
    r = client.post("/api/v1/auth/token", data={"username": EMAIL_A, "password": "mauvais"})
    assert r.status_code == 401, r.text


def test_login_rate_limiting():
    _clean_db()
    client.post("/api/v1/auth/register", json={"email": EMAIL_A, "password": "motdepasse123"})
    codes = []
    for _ in range(6):
        r = client.post("/api/v1/auth/token", data={"username": EMAIL_A, "password": "mauvais"})
        codes.append(r.status_code)
    assert 429 in codes


def test_xss_content_escaped():
    _clean_db()
    payload = {
        "title": "XSS",
        "original_url": "https://example.com/xss",
        "source": "test",
        "content": "<script>alert(1)</script>",
    }
    r = client.post("/api/v1/documents/", json=payload)
    assert r.status_code == 200, r.text
    assert "&lt;script&gt;" in r.json()["content"]
    assert "<script>" not in r.json()["content"]


def test_ownership_other_user_cannot_update():
    _clean_db()
    app.dependency_overrides[get_current_user] = lambda: _override_user(1)
    payload = {
        "title": "Doc prive",
        "original_url": "https://example.com/private",
        "source": "test",
        "content": "contenu",
    }
    r = client.post("/api/v1/documents/", json=payload)
    assert r.status_code == 200, r.text
    doc_id = r.json()["id"]

    app.dependency_overrides[get_current_user] = lambda: _override_user(2)
    r = client.put(f"/api/v1/documents/{doc_id}", json={"title": "Hack"})
    assert r.status_code == 404, r.text
    r = client.delete(f"/api/v1/documents/{doc_id}")
    assert r.status_code == 404, r.text


def test_ownership_owner_can_update():
    _clean_db()
    app.dependency_overrides[get_current_user] = lambda: _override_user(1)
    payload = {
        "title": "Doc prive",
        "original_url": "https://example.com/private2",
        "source": "test",
        "content": "contenu",
    }
    r = client.post("/api/v1/documents/", json=payload)
    assert r.status_code == 200, r.text
    doc_id = r.json()["id"]
    assert r.json()["user_id"] == 1

    r = client.put(f"/api/v1/documents/{doc_id}", json={"title": "Modifie"})
    assert r.status_code == 200, r.text
    assert r.json()["title"] == "Modifie"

    r = client.delete(f"/api/v1/documents/{doc_id}")
    assert r.status_code == 200, r.text


def test_password_reset_flow(monkeypatch):
    import re
    import app.api.v1.auth as auth_module

    _clean_db()
    client.post("/api/v1/auth/register", json={"email": EMAIL_A, "password": "motdepasse123"})
    sent = {}

    def fake_send_email(to, subject, body):
        sent["to"] = to
        sent["body"] = body
        return True

    monkeypatch.setattr(auth_module, "send_email", fake_send_email)
    r = client.post("/api/v1/auth/forgot-password", json={"email": EMAIL_A})
    assert r.status_code == 200, r.text
    assert sent["to"] == EMAIL_A
    match = re.search(r"token=([^\s]+)", sent["body"])
    assert match, sent["body"]
    token = match.group(1)

    r = client.post("/api/v1/auth/reset-password", json={"token": token, "new_password": "nouveaupass123"})
    assert r.status_code == 200, r.text
    assert client.post("/api/v1/auth/token", data={"username": EMAIL_A, "password": "motdeppasse123"}).status_code == 401
    assert client.post("/api/v1/auth/token", data={"username": EMAIL_A, "password": "nouveaupass123"}).status_code == 200

    # Jeton invalide refuse.
    assert client.post("/api/v1/auth/reset-password", json={"token": "bad", "new_password": "nouveaupass123"}).status_code == 400


def test_forgot_password_unknown_email_generic(monkeypatch):
    import app.api.v1.auth as auth_module
    _clean_db()
    called = []
    monkeypatch.setattr(auth_module, "send_email", lambda *a, **k: called.append(a))
    r = client.post("/api/v1/auth/forgot-password", json={"email": "inconnu@example.com"})
    assert r.status_code == 200
    assert called == []


def test_invalid_token_returns_401_not_500():
    import pytest
    from fastapi import HTTPException
    from app.dependencies import get_current_user

    with pytest.raises(HTTPException) as exc:
        get_current_user(token="jeton-invalide", db=None)
    assert exc.value.status_code == 401
