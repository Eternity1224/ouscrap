from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_create_collection():
    payload = {"status": "pending"}
    r = client.post("/api/v1/collections/", json=payload)
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "pending"
    assert "profile_id" not in r.json()

    r = client.get("/api/v1/collections/")
    assert r.status_code == 200
