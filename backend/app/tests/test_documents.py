from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_and_read_document():
    payload = {
        "title": "Test Doc",
        "original_url": "https://example.com/test",
        "source": "test",
        "category": "Audit",
        "content": "contenu test",
    }
    r = client.post("/api/v1/documents/", json=payload)
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["title"] == "Test Doc"
    assert data["id"] is not None

    r = client.get(f"/api/v1/documents/{data['id']}")
    assert r.status_code == 200
    assert r.json()["title"] == "Test Doc"

    r = client.get("/api/v1/documents/")
    assert r.status_code == 200
    assert len(r.json()) >= 1

    r = client.put(f"/api/v1/documents/{data['id']}", json={"read_status": True})
    assert r.status_code == 200
    assert r.json()["read_status"] is True

    r = client.delete(f"/api/v1/documents/{data['id']}")
    assert r.status_code == 200
