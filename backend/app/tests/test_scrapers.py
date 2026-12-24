from app.scrapers.normalizer import normalize_document
from app.scrapers.registry import REGISTRY

def test_normalizer():
    raw = {"title": "T", "url": "https://x.com", "source": "s", "content": "c", "category": "cat"}
    doc = normalize_document(raw)
    assert doc["title"] == "T"
    assert doc["source"] == "s"

def test_registry_empty():
    assert isinstance(REGISTRY, dict)
