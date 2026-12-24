from app.services.deduplication_service import url_fingerprint, content_fingerprint

def test_url_fingerprint():
    fp = url_fingerprint("https://example.com")
    assert len(fp) == 64
    assert url_fingerprint("https://example.com") == fp

def test_content_fingerprint():
    fp = content_fingerprint("contenu")
    assert len(fp) == 64
