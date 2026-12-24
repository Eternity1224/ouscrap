from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.source import Source
from app.scrapers.registry import REGISTRY
from app.schemas.source import SourceCreate


def get_source(db: Session, source_id: int):
    return db.query(Source).filter(Source.id == source_id).first()


def get_sources(db: Session, skip: int = 0, limit: int = 100, only_active: bool = False):
    q = db.query(Source)
    if only_active:
        q = q.filter(Source.active.is_(True))
    return q.order_by(Source.id).offset(skip).limit(limit).all()


def create_source(db: Session, source: SourceCreate):
    db_source = Source(**source.model_dump())
    db.add(db_source)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    db.refresh(db_source)
    return db_source


def update_source(db: Session, source_id: int, data: dict):
    db_source = get_source(db, source_id)
    if not db_source:
        return None
    for key, value in data.items():
        if value is not None:
            setattr(db_source, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return False
    db.refresh(db_source)
    return db_source


def delete_source(db: Session, source_id: int):
    db_source = get_source(db, source_id)
    if db_source:
        db.delete(db_source)
        db.commit()
    return db_source


def seed_default_sources(db: Session) -> int:
    """Cree les lignes Source correspondant aux scrapers enregistres (sans ecraser l'existant)."""
    created = 0
    for name, scraper_cls in REGISTRY.items():
        if db.query(Source).filter(Source.name == name).first():
            continue
        db.add(
            Source(
                name=name,
                url=getattr(scraper_cls, "LIST_URL", "") or "",
                type="html",
                active=bool(getattr(scraper_cls, "ENABLED_BY_DEFAULT", True)),
            )
        )
        created += 1
    if created:
        db.commit()
    return created
