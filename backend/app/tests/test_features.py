import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import app.main as main_module
from app.main import app
from app.dependencies import get_current_user
from app.scrapers.manager import ScraperManager
from app.services.source_service import seed_default_sources
from app.tasks import processing_tasks

client = TestClient(app)


def _as(user_id: int):
    app.dependency_overrides[get_current_user] = lambda: {"sub": str(user_id), "id": user_id}


def _doc(url: str, title: str = "Doc", **extra):
    payload = {"title": title, "original_url": url, "source": "test", "content": "contenu"}
    payload.update(extra)
    return payload


def _create_doc(title="Doc", url="https://example.com/d", **extra):
    r = client.post("/api/v1/documents/", json=_doc(url, title, **extra))
    assert r.status_code == 200, r.text
    return r.json()


def test_collection_run_scrapes_normalizes_dedupes_classifies(monkeypatch):
    _as(1)
    r = client.post("/api/v1/categories/", json={"name": "Cybersecurite"})
    assert r.status_code == 200, r.text
    r = client.post("/api/v1/keywords/", json={"term": "audit"})
    assert r.status_code == 200, r.text
    def fake_run(self, name):
        return [
            {
                "title": "Audit <securite>",
                "original_url": "https://example.com/job/1",
                "source": name,
                "content": "audit de cybersecurite",
                "category": "",
                "publication_date": "2026-12-15",
                "deadline": "2027-01-11",
            },
            {
                "title": "Audit doublon",
                "original_url": "https://example.com/job/1/",
                "source": name,
                "content": "audit",
                "category": "",
            },
        ]

    monkeypatch.setattr(ScraperManager, "run", fake_run)

    r = client.post("/api/v1/collections/run", json={"sources": ["free-work"]})
    assert r.status_code == 200, r.text
    col = r.json()
    assert col["status"] == "completed"
    assert col["results_count"] == 1

    results = client.get(f"/api/v1/collections/{col['id']}/results").json()
    assert [x["status"] for x in results] == ["new", "duplicate"]

    docs = client.get("/api/v1/documents/search", params={"q": "Audit"}).json()
    assert docs["total"] == 1
    doc = docs["items"][0]
    assert doc["title"] == "Audit &lt;securite&gt;"
    assert doc["category"] == "Cybersecurite"
    assert doc["relevance_score"] == 1.0
    assert "audit" in doc["keywords_detected"]
    assert doc["publication_date"].startswith("2026-12-15")
    assert doc["deadline"].startswith("2027-01-11")


def test_collection_run_uses_keywords_and_categories(monkeypatch):
    _as(1)
    r = client.post("/api/v1/categories/", json={"name": "Cybersecurite"})
    assert r.status_code == 200, r.text
    r = client.post("/api/v1/keywords/", json={"term": "audit"})
    assert r.status_code == 200, r.text

    def fake_run(self, name):
        return [
            {
                "title": "Audit sans profil",
                "original_url": "https://example.com/sans-profil/1",
                "source": name,
                "content": "audit de cybersecurite",
                "category": "",
                "publication_date": "2026-12-20",
                "deadline": "2027-02-01",
            }
        ]

    monkeypatch.setattr(ScraperManager, "run", fake_run)
    r = client.post("/api/v1/collections/run", json={"sources": ["free-work"]})
    assert r.status_code == 200, r.text
    col = r.json()
    assert col["status"] == "completed"
    assert col["results_count"] == 1

    docs = client.get("/api/v1/documents/search", params={"q": "sans profil"}).json()
    assert docs["total"] == 1
    doc = docs["items"][0]
    assert doc["category"] == "Cybersecurite"
    assert doc["relevance_score"] == 1.0

    # L'API des profils a ete retiree (mots-cles et categories la remplacent).
    assert client.get("/api/v1/profiles/").status_code == 404


def test_collection_run_records_scraper_errors(monkeypatch):
    _as(1)

    def failing_run(self, name):
        raise RuntimeError("anti-bot")

    monkeypatch.setattr(ScraperManager, "run", failing_run)
    r = client.post("/api/v1/collections/run", json={"sources": ["j360"]})
    assert r.status_code == 200, r.text
    col = r.json()
    assert col["status"] == "completed"
    assert col["results_count"] == 0
    results = client.get(f"/api/v1/collections/{col['id']}/results").json()
    assert results[0]["status"] == "error"


def test_collection_run_is_user_scoped_and_rejects_unknown_source():
    _as(1)
    assert client.post("/api/v1/collections/run", json={"sources": ["nope"]}).status_code == 400
    col = client.post("/api/v1/collections/", json={"status": "pending"}).json()

    _as(2)
    assert client.get(f"/api/v1/collections/{col['id']}").status_code == 404
    assert client.delete(f"/api/v1/collections/{col['id']}").status_code == 404
    assert client.get(f"/api/v1/collections/{col['id']}/results").status_code == 404


def test_search_filters():
    _as(1)
    _create_doc("Alpha", "https://example.com/a", favorite=True, archived=True)
    _create_doc("Beta", "https://example.com/b")
    assert client.get("/api/v1/documents/search", params={"favorite": "true"}).json()["total"] == 0
    assert client.get("/api/v1/documents/search", params={"favorite": "true", "archived": "true"}).json()["total"] == 1
    assert client.get("/api/v1/documents/search", params={"archived": "true"}).json()["total"] == 1
    assert client.get("/api/v1/documents/search", params={"q": "et"}).json()["total"] == 1
    assert client.get("/api/v1/documents/search", params={"q": "%"}).json()["total"] == 0


def test_notes_crud_and_ownership():
    _as(1)
    doc = _create_doc()
    r = client.post(f"/api/v1/documents/{doc['id']}/notes", json={"content": "<b>note</b>"})
    assert r.status_code == 200, r.text
    note = r.json()
    assert note["content"] == "&lt;b&gt;note&lt;/b&gt;"

    assert len(client.get(f"/api/v1/documents/{doc['id']}/notes").json()) == 1
    r = client.put(f"/api/v1/documents/{doc['id']}/notes/{note['id']}", json={"content": "maj"})
    assert r.status_code == 200 and r.json()["content"] == "maj"

    _as(2)
    assert client.get(f"/api/v1/documents/{doc['id']}/notes").status_code == 404
    assert client.put(f"/api/v1/documents/{doc['id']}/notes/{note['id']}", json={"content": "hack"}).status_code == 404
    assert client.delete(f"/api/v1/documents/{doc['id']}/notes/{note['id']}").status_code == 404

    _as(1)
    assert client.delete(f"/api/v1/documents/{doc['id']}/notes/{note['id']}").status_code == 200
    assert client.get(f"/api/v1/documents/{doc['id']}/notes").json() == []


def test_sources_crud_and_seed(db_session):
    _as(1)
    assert seed_default_sources(db_session) == 5
    assert seed_default_sources(db_session) == 0

    r = client.get("/api/v1/sources/")
    assert r.status_code == 200
    sources = r.json()
    assert len(sources) == 5
    by_name = {s["name"]: s for s in sources}
    assert by_name["j360"]["active"] is False
    assert by_name["free-work"]["active"] is True

    # Les mutations de sources sont reservees aux administrateurs.
    assert client.post("/api/v1/sources/", json={"name": "custom", "url": "https://example.com", "type": "rss"}).status_code == 403
    app.dependency_overrides[get_current_user] = lambda: {"sub": "1", "id": 1, "is_admin": True}
    try:
        r = client.post("/api/v1/sources/", json={"name": "custom", "url": "https://example.com", "type": "rss"})
        assert r.status_code == 200, r.text
        src_id = r.json()["id"]
        assert client.post("/api/v1/sources/", json={"name": "custom", "url": "https://x.com", "type": "rss"}).status_code == 409
        assert client.get(f"/api/v1/sources/{src_id}").status_code == 200
        assert client.delete(f"/api/v1/sources/{src_id}").status_code == 200
        assert client.get(f"/api/v1/sources/{src_id}").status_code == 404
    finally:
        _as(1)


def test_crud_update_delete():
    _as(1)
    cat = client.post("/api/v1/categories/", json={"name": "Cat"}).json()
    r = client.put(f"/api/v1/categories/{cat['id']}", json={"description": "desc"})
    assert r.status_code == 200 and r.json()["description"] == "desc"
    assert client.delete(f"/api/v1/categories/{cat['id']}").status_code == 200
    assert client.get(f"/api/v1/categories/{cat['id']}").status_code == 404

    kw = client.post("/api/v1/keywords/", json={"term": "terme"}).json()
    r = client.put(f"/api/v1/keywords/{kw['id']}", json={"active": False})
    assert r.status_code == 200 and r.json()["active"] is False
    assert client.delete(f"/api/v1/keywords/{kw['id']}").status_code == 200

    assert client.post("/api/v1/settings/", json={"key": "theme", "value": "dark"}).status_code == 200
    r = client.put("/api/v1/settings/theme", json={"value": "light"})
    assert r.status_code == 200 and r.json()["value"] == "light"
    assert client.delete("/api/v1/settings/theme").status_code == 200
    assert client.get("/api/v1/settings/theme").status_code == 404


def test_auth_me_and_change_password():
    app.dependency_overrides.pop(get_current_user, None)
    try:
        r = client.post("/api/v1/auth/register", json={"email": "me@example.com", "password": "motdepasse123"})
        assert r.status_code == 201, r.text
        r = client.post("/api/v1/auth/token", data={"username": "me@example.com", "password": "motdepasse123"})
        assert r.status_code == 200, r.text
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

        me = client.get("/api/v1/auth/me", headers=headers)
        assert me.status_code == 200 and me.json()["email"] == "me@example.com"

        r = client.post(
            "/api/v1/auth/change-password",
            json={"current_password": "mauvais", "new_password": "nouveaupass123"},
            headers=headers,
        )
        assert r.status_code == 400
        r = client.post(
            "/api/v1/auth/change-password",
            json={"current_password": "motdepasse123", "new_password": "nouveaupass123"},
            headers=headers,
        )
        assert r.status_code == 200
        assert client.post("/api/v1/auth/token", data={"username": "me@example.com", "password": "nouveaupass123"}).status_code == 200
    finally:
        _as(1)


def test_processing_task(monkeypatch, session_factory):
    _as(1)
    client.post("/api/v1/categories/", json={"name": "Audit"})
    client.post("/api/v1/keywords/", json={"term": "securite"})
    doc = _create_doc("Rapport", "https://example.com/r", content="audit de securite")
    monkeypatch.setattr(processing_tasks, "SessionLocal", session_factory)
    result = processing_tasks.process_document(doc["id"])
    assert result["status"] == "processed"
    assert result["relevance_score"] == 1.0
    assert result["category"] == "Audit"


def test_websocket_requires_auth_and_pong(monkeypatch, session_factory):
    monkeypatch.setattr(main_module, "SessionLocal", session_factory)
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws?token=bad"):
            pass

    app.dependency_overrides.pop(get_current_user, None)
    try:
        r = client.post("/api/v1/auth/register", json={"email": "ws@example.com", "password": "motdepasse123"})
        assert r.status_code == 201, r.text
        r = client.post("/api/v1/auth/token", data={"username": "ws@example.com", "password": "motdepasse123"})
        token = r.json()["access_token"]
    finally:
        _as(1)

    with client.websocket_connect(f"/ws?token={token}") as ws:
        ws.send_text("ping")
        assert ws.receive_text() == "pong"


def test_websocket_rooms_are_user_scoped():
    import asyncio
    from app.websocket.manager import ConnectionManager

    class FakeWebSocket:
        def __init__(self):
            self.accepted = False
            self.messages = []

        async def accept(self):
            self.accepted = True

        async def send_text(self, message):
            self.messages.append(message)

    async def scenario():
        manager = ConnectionManager()
        ws1, ws2 = FakeWebSocket(), FakeWebSocket()
        await manager.connect(ws1, 1)
        await manager.connect(ws2, 2)
        await manager.send_to_user(1, "Nouveau document : prive")
        assert ws1.messages == ["Nouveau document : prive"]
        assert ws2.messages == []
        manager.disconnect(ws1, 1)
        assert 1 not in manager.rooms
        assert 2 in manager.rooms

    asyncio.run(scenario())


def test_error_messages_accented_frontend_only_not_relevant():
    # Garde-fou : les textes stockes ne contiennent plus d'entites d'apostrophe.
    _as(1)
    doc = _create_doc(title="Prestation d'un SOC", url="https://example.com/apostrophe")
    assert doc["title"] == "Prestation d'un SOC"


def test_relevance_updates_existing_documents_when_keywords_change():
    _as(1)
    doc = _create_doc(title="Audit de securite", url="https://example.com/rel/1", content="audit et securite reseau")
    assert doc["relevance_score"] == 0.0

    # Ajout de mot-cle : le document existant est recalcule immediatement.
    kw1 = client.post("/api/v1/keywords/", json={"term": "audit"}).json()
    updated = client.get(f"/api/v1/documents/{doc['id']}").json()
    assert updated["relevance_score"] == 1.0
    assert updated["keywords_detected"] == "audit"

    # Second mot-cle non present : le score devient 1/2.
    kw2 = client.post("/api/v1/keywords/", json={"term": "blockchain"}).json()
    updated = client.get(f"/api/v1/documents/{doc['id']}").json()
    assert updated["relevance_score"] == 0.5

    # Desactivation d'un mot-cle : seuls les mots-cles actifs comptent.
    client.put(f"/api/v1/keywords/{kw2['id']}", json={"active": False})
    updated = client.get(f"/api/v1/documents/{doc['id']}").json()
    assert updated["relevance_score"] == 1.0

    # Suppression du dernier mot-cle actif : le score retombe a zero.
    client.delete(f"/api/v1/keywords/{kw1['id']}")
    updated = client.get(f"/api/v1/documents/{doc['id']}").json()
    assert updated["relevance_score"] == 0.0
    assert updated["keywords_detected"] is None


def test_relevance_ignores_excluded_keywords_and_matches_html_entities():
    _as(1)
    client.post("/api/v1/keywords/", json={"term": "conformité"})
    client.post("/api/v1/keywords/", json={"term": "audit", "excluded": True})
    doc = _create_doc(
        title="Audit & conformité",
        url="https://example.com/rel/2",
        content="Audit & conformité RGPD",
    )
    assert doc["relevance_score"] == 1.0
    assert doc["keywords_detected"] == "conformité"


def test_relevance_is_scoped_by_user():
    _as(1)
    client.post("/api/v1/keywords/", json={"term": "reseau"})
    _as(2)
    doc = _create_doc(title="Audit reseau", url="https://example.com/rel/3", content="reseau")
    assert doc["relevance_score"] == 0.0
