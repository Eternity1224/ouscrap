from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.collection import Collection
from app.models.collection_result import CollectionResult
from app.models.document import Document
from app.models.keyword import Keyword
from app.models.source import Source
from app.scrapers.manager import ScraperManager
from app.scrapers.normalizer import normalize_document
from app.scrapers.registry import REGISTRY
from app.services.classification_service import classify_document
from app.services.deduplication_service import url_fingerprint
from app.services.relevance_service import compute_relevance, matched_keywords
from app.utils.logging import logger


def _url_key(url: str) -> str:
    return (url or "").strip().rstrip("/")


def get_user_keywords(db: Session, user_id: int | None) -> list[str]:
    q = db.query(Keyword).filter(Keyword.active.is_(True))
    if user_id is not None:
        q = q.filter(Keyword.user_id == user_id)
    return [kw.term for kw in q.all() if not kw.excluded and kw.term]


def get_user_categories(db: Session, user_id: int | None) -> list[str]:
    q = db.query(Category)
    if user_id is not None:
        q = q.filter(Category.user_id == user_id)
    return [cat.name for cat in q.all() if cat.name]


def _active_scraper_names(db: Session, override: list[str] | None = None) -> list[str]:
    if override is not None:
        return [name for name in override if name in REGISTRY]
    names = [s.name for s in db.query(Source).filter(Source.active.is_(True)).all()]
    if not names:
        # Table non initialisee (ex. tests) : scrapers actifs par defaut uniquement.
        names = [name for name, cls in REGISTRY.items() if getattr(cls, "ENABLED_BY_DEFAULT", True)]
    return [name for name in names if name in REGISTRY]


def _scrape_all(manager: ScraperManager, names: list[str]) -> list[tuple[str, list | Exception]]:
    """Execute les scrapers en parallele (les appels reseau ne dependent pas de la base)."""
    if not names:
        return []
    workers = min(4, len(names))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [(name, pool.submit(manager.run, name)) for name in names]
        results = []
        for name, future in futures:
            try:
                results.append((name, future.result()))
            except Exception as exc:
                results.append((name, exc))
        return results


def run_collection_job(db: Session, collection: Collection, sources: list[str] | None = None) -> Collection:
    """Execute une collecte : scrape, normalise, deduplique, classe, score et enregistre."""
    collection.status = "running"
    collection.started_at = datetime.now(timezone.utc)
    db.commit()

    keywords = get_user_keywords(db, collection.user_id)
    categories = get_user_categories(db, collection.user_id)
    manager = ScraperManager()

    if collection.user_id is not None:
        existing_docs = db.query(Document).filter(Document.user_id == collection.user_id).all()
    else:
        existing_docs = db.query(Document).all()
    docs_by_url = {
        url_fingerprint(_url_key(doc.original_url)): doc
        for doc in existing_docs
        if doc.original_url
    }
    seen = set(docs_by_url)

    new_count = 0
    try:
        names = _active_scraper_names(db, sources)
        for name, outcome in _scrape_all(manager, names):
            if isinstance(outcome, Exception):
                logger.warning("Scraper %s en echec : %s", name, outcome)
                db.add(
                    CollectionResult(
                        collection_id=collection.id,
                        document_id=None,
                        title=f"[{name}] erreur de collecte",
                        url="",
                        source=name,
                        status="error",
                    )
                )
                db.commit()
                continue

            for raw in outcome or []:
                if not isinstance(raw, dict):
                    continue
                item = normalize_document(raw)
                url = (item.get("original_url") or "").strip()
                if not url:
                    continue
                title = (item.get("title") or "Sans titre")[:500]
                source = (item.get("source") or name)[:200]

                fingerprint = url_fingerprint(_url_key(url))
                if fingerprint in seen:
                    existing = docs_by_url.get(fingerprint)
                    if existing is not None:
                        updated = False
                        if existing.publication_date is None and item.get("publication_date"):
                            existing.publication_date = item["publication_date"]
                            updated = True
                        if existing.deadline is None and item.get("deadline"):
                            existing.deadline = item["deadline"]
                            updated = True
                        if not existing.region and item.get("region"):
                            existing.region = item["region"]
                            updated = True
                        if updated:
                            db.commit()
                    db.add(
                        CollectionResult(
                            collection_id=collection.id,
                            document_id=None,
                            title=title,
                            url=url[:2000],
                            source=source,
                            status="duplicate",
                        )
                    )
                    continue

                text = f"{title} {(item.get('content') or '')}"
                category = item.get("category") or None
                if not category and categories:
                    category = classify_document(text, categories)
                score = compute_relevance(text, keywords)
                detected = matched_keywords(text, keywords)
                content = item.get("content") or ""

                doc = Document(
                    title=title,
                    original_url=url[:2000],
                    source=source,
                    content=content[:5000] if content else None,
                    category=category,
                    region=item.get("region") or None,
                    keywords_detected=", ".join(detected) or None,
                    relevance_score=score,
                    publication_date=item.get("publication_date"),
                    deadline=item.get("deadline"),
                    user_id=collection.user_id,
                )
                db.add(doc)
                db.flush()
                db.add(
                    CollectionResult(
                        collection_id=collection.id,
                        document_id=doc.id,
                        title=title,
                        url=url[:2000],
                        source=source,
                        status="new",
                    )
                )
                seen.add(fingerprint)
                docs_by_url[fingerprint] = doc
                new_count += 1

        collection.results_count = new_count
        collection.status = "completed"
    except Exception:
        logger.exception("Echec de la collecte %s", collection.id)
        db.rollback()
        collection = db.query(Collection).filter(Collection.id == collection.id).first()
        if collection:
            collection.status = "failed"
    finally:
        collection.finished_at = datetime.now(timezone.utc)
        db.commit()
    return collection
