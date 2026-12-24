from fastapi.testclient import TestClient
from app.main import app
from app.dependencies import get_current_user

client = TestClient(app)


def _as(user_id: int):
    app.dependency_overrides[get_current_user] = lambda: {"sub": str(user_id), "id": user_id}


def _doc(url: str, title: str = "Doc"):
    return {"title": title, "original_url": url, "source": "test", "content": "contenu"}


def test_endpoints_require_auth_without_override():
    # Retire l'override pour verifier que les routes sont bien protegees.
    app.dependency_overrides.pop(get_current_user, None)
    try:
        for path in (
            "/api/v1/documents/",
            "/api/v1/categories/",
            "/api/v1/keywords/",
            "/api/v1/collections/",
            "/api/v1/settings/",
            "/api/v1/favorites/",
            "/api/v1/archives/",
            "/api/v1/exports/csv",
            "/api/v1/dashboard/",
            "/api/v1/sources/",
        ):
            r = client.get(path)
            assert r.status_code == 401, (path, r.status_code)
    finally:
        _as(1)


def test_documents_are_scoped_by_user():
    _as(1)
    assert client.post("/api/v1/documents/", json=_doc("https://example.com/a")).status_code == 200
    doc_id = client.get("/api/v1/documents/").json()[0]["id"]

    _as(2)
    assert client.get("/api/v1/documents/").json() == []
    assert client.get(f"/api/v1/documents/{doc_id}").status_code == 404
    assert client.get("/api/v1/exports/csv").text.strip().splitlines() == ["id,title,source,category,url"]
    assert client.get("/api/v1/exports/json").json() == []


def test_duplicate_document_returns_409():
    _as(1)
    payload = _doc("https://example.com/dup")
    assert client.post("/api/v1/documents/", json=payload).status_code == 200
    assert client.post("/api/v1/documents/", json=payload).status_code == 409


def test_duplicate_category_returns_409():
    _as(1)
    assert client.post("/api/v1/categories/", json={"name": "Audit"}).status_code == 200
    assert client.post("/api/v1/categories/", json={"name": "Audit"}).status_code == 409


def test_escape_is_idempotent():
    _as(1)
    payload = _doc("https://example.com/xss", title="<b>Titre</b>")
    payload["content"] = "<script>alert(1)</script>"
    r = client.post("/api/v1/documents/", json=payload)
    assert r.status_code == 200
    doc = r.json()
    assert doc["title"] == "&lt;b&gt;Titre&lt;/b&gt;"
    assert doc["content"] == "&lt;script&gt;alert(1)&lt;/script&gt;"
    r = client.put(f"/api/v1/documents/{doc['id']}", json={"content": doc["content"]})
    assert r.status_code == 200
    assert r.json()["content"] == doc["content"]


def test_weak_password_rejected():
    r = client.post("/api/v1/auth/register", json={"email": "weak@example.com", "password": "123"})
    assert r.status_code == 422


def test_export_csv_formula_protection():
    _as(1)
    payload = _doc("https://example.com/formula", title="=cmd|' /C calc'!A0")
    assert client.post("/api/v1/documents/", json=payload).status_code == 200
    body = client.get("/api/v1/exports/csv").text
    assert "'=cmd" in body


def test_limit_is_bounded():
    _as(1)
    r = client.get("/api/v1/documents/?limit=1000000")
    assert r.status_code == 422
