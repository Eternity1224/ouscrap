from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert "OuScrap" in r.json()["app"]

def test_dashboard():
    r = client.get("/api/v1/dashboard/")
    assert r.status_code == 200
    assert "total_documents" in r.json()
