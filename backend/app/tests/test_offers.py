from datetime import datetime, timedelta, timezone

from app.utils.region import extract_region
from app.utils.validity import validity_status

from app.tests.conftest import client


def _iso(dt):
    return dt.replace(tzinfo=None).isoformat()


def _create(title, url, **extra):
    payload = {"title": title, "original_url": url, "source": "test", "content": "audit", **extra}
    r = client.post("/api/v1/documents/", json=payload)
    assert r.status_code == 200, r.text
    return r.json()


def test_extract_region_from_source_urls():
    assert extract_region("https://marches-publics.com/appel-offre/ile-de-france/paris/paris/2461500") == "Île-de-France"
    assert extract_region("https://marches-publics.com/appel-offre/outre-mer/mayotte/bandraboua/2456815") == "Mayotte"
    assert extract_region("https://wuripay.com/marches-publics/benin/ao/offre-123") == "Bénin"
    assert extract_region("https://www.free-work.com/fr/tech-it/job-mission/123") == "France"
    assert extract_region("https://example.com/offre") is None


def test_validity_status_thresholds():
    now = datetime(2026, 12, 23, 12, 0, 0)
    assert validity_status(None, now) == "unknown"
    assert validity_status(now - timedelta(hours=1), now) == "expired"
    assert validity_status(now + timedelta(days=3), now) == "expiring"
    assert validity_status(now + timedelta(days=20), now) == "valid"


def test_documents_sorted_by_validity_relevance_and_region():
    client.post("/api/v1/keywords/", json={"term": "audit"})
    now = datetime.now(timezone.utc)
    soon = _iso(now + timedelta(days=2))
    later = _iso(now + timedelta(days=20))
    past = _iso(now - timedelta(days=2))

    expired = _create("Expiree", "https://example.com/offre/expiree", deadline=past)
    no_deadline = _create("Sans date", "https://example.com/offre/sans-date", region="France")
    active_soon = _create("Active proche", "https://example.com/offre/proche", deadline=soon, region="France", content="rien")
    active_low = _create("Active peu pertinente", "https://example.com/offre/faible", deadline=later, region="Bénin", content="rien")
    active_fr = _create("Active pertinente France", "https://example.com/offre/fr", deadline=later, region="France")
    active_bj = _create("Active pertinente Benin", "https://example.com/offre/bj", deadline=later, region="Bénin")

    # Par defaut : du plus pertinent au moins pertinent (puis validite, region).
    # L'offre expiree est archivee automatiquement et n'apparait plus dans Documents.
    result = client.get("/api/v1/documents/search").json()
    ids = [item["id"] for item in result["items"]]
    assert ids == [
        active_bj["id"],
        active_fr["id"],
        no_deadline["id"],
        active_soon["id"],
        active_low["id"],
    ]
    assert expired["id"] not in ids
    by_id = {item["id"]: item for item in result["items"]}
    assert by_id[active_bj["id"]]["validity_status"] == "valid"
    assert by_id[active_soon["id"]]["validity_status"] == "expiring"
    assert by_id[no_deadline["id"]]["validity_status"] == "unknown"

    archived = client.get("/api/v1/documents/search", params={"archived": "true"}).json()
    archived_ids = [item["id"] for item in archived["items"]]
    assert expired["id"] in archived_ids
    archived_doc = next(item for item in archived["items"] if item["id"] == expired["id"])
    assert archived_doc["validity_status"] == "expired"
    assert archived_doc["archived_at"] is not None

    by_validity = client.get("/api/v1/documents/search", params={"sort": "validite"}).json()
    assert [item["id"] for item in by_validity["items"]] == [
        active_soon["id"],
        active_bj["id"],
        active_fr["id"],
        active_low["id"],
        no_deadline["id"],
    ]

    by_region = client.get("/api/v1/documents/search", params={"sort": "region"}).json()
    assert by_region["items"][0]["region"] == "Bénin"

    recent = client.get("/api/v1/documents/search", params={"sort": "recent"}).json()
    assert [item["id"] for item in recent["items"]][0] == max(ids)

    # La region est aussi deduite automatiquement de l'URL a la creation.
    auto = _create(
        "Auto region",
        "https://marches-publics.com/appel-offre/bretagne/finistere/brest/2468502",
        deadline=later,
    )
    assert auto["region"] == "Bretagne"

    stats = client.get("/api/v1/dashboard/").json()
    assert "expired" not in stats["documents_by_validity"]
    assert stats["documents_by_validity"]["unknown"] == 1
    assert stats["total_documents"] == 6  # 5 actifs + l'offre sans date limite
    assert stats["documents_by_region"]["Bénin"] >= 2
    assert 0 <= stats["average_relevance"] <= 100
    assert stats["recent_documents"][0]["deadline"] is not None


def test_default_keywords_seeded_once_and_deletable(db_session):
    from app.services.keyword_service import DEFAULT_KEYWORDS, seed_default_keywords
    from app.services.user_service import create_user
    from app.schemas.user import UserCreate
    from app.models.keyword import Keyword
    from app.models.user import User

    user1 = create_user(db_session, UserCreate(email="defaults1@example.com", password="motdepasse123"))
    user2 = create_user(db_session, UserCreate(email="defaults2@example.com", password="motdepasse123"))
    terms1 = [kw.term for kw in db_session.query(Keyword).filter(Keyword.user_id == user1.id).all()]
    terms2 = [kw.term for kw in db_session.query(Keyword).filter(Keyword.user_id == user2.id).all()]
    assert len(terms1) == len(DEFAULT_KEYWORDS) == len(terms2)
    assert terms1 == terms2

    # L'utilisateur peut supprimer un mot-cle par defaut : il n'est pas re-ajoute au redemarrage.
    victim = db_session.query(Keyword).filter(Keyword.user_id == user1.id, Keyword.term == terms1[0]).first()
    db_session.delete(victim)
    db_session.commit()
    assert seed_default_keywords(db_session, user1.id) == 0
    remaining = [kw.term for kw in db_session.query(Keyword).filter(Keyword.user_id == user1.id).all()]
    assert terms1[0] not in remaining
    assert len(remaining) == len(DEFAULT_KEYWORDS) - 1
    assert db_session.query(User).filter(User.id == user1.id).first() is not None


def test_default_keywords_match_unaccented_documents():
    from types import SimpleNamespace
    from app.services.relevance_service import matched_keywords

    kws = [SimpleNamespace(term="cybersécurité"), SimpleNamespace(term="sécurité")]
    assert matched_keywords("Cyber securite et cybersecurite", kws) == ["cybersécurité", "sécurité"]


def test_expired_offers_archived_then_purged_after_three_hours(db_session):
    from datetime import datetime, timedelta
    from app.models.document import Document
    from app.services.offer_lifecycle_service import process_offer_lifecycle

    base = datetime(2026, 12, 23, 12, 0, 0)
    expired = _create("Offre expiree", "https://example.com/lifecycle/expiree", deadline=(base - timedelta(hours=1)).isoformat())
    future = _create("Offre future", "https://example.com/lifecycle/future", deadline=(base + timedelta(days=2)).isoformat())

    # Une offre future archivee manuellement ne doit jamais etre purgee par ce mecanisme.
    future_row = db_session.query(Document).filter(Document.id == future["id"]).first()
    future_row.archived = True
    future_row.archived_at = base - timedelta(hours=5)
    db_session.commit()

    first = process_offer_lifecycle(db_session, now=base)
    assert first["archived"] >= 1
    assert first["deleted"] == 0
    db_session.expire_all()
    expired_row = db_session.query(Document).filter(Document.id == expired["id"]).first()
    assert expired_row.archived is True
    assert expired_row.archived_at == base

    # Toujours present 2 h 59 apres archivage.
    too_early = process_offer_lifecycle(db_session, now=base + timedelta(hours=2, minutes=59))
    assert too_early["deleted"] == 0
    assert db_session.query(Document).filter(Document.id == expired["id"]).first() is not None

    # Supprime definitivement 3 h apres archivage (uniquement les offres expirees).
    later = process_offer_lifecycle(db_session, now=base + timedelta(hours=3, minutes=1))
    assert later["deleted"] == 1
    assert db_session.query(Document).filter(Document.id == expired["id"]).first() is None
    assert db_session.query(Document).filter(Document.id == future["id"]).first() is not None


def test_schedule_defaults_to_two_hours_and_can_be_adjusted(db_session):
    from app.models.user_settings import UserSettings
    from app.tasks.scheduler import get_schedule_config

    assert get_schedule_config(db_session, 1) == (True, 120)
    db_session.add(UserSettings(key="schedule_enabled", value="false", user_id=1))
    db_session.add(UserSettings(key="schedule_frequency_minutes", value="30", user_id=1))
    db_session.commit()
    assert get_schedule_config(db_session, 1) == (False, 30)
