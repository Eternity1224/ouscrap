from sqlalchemy.orm import Session
from app.models.collection import Collection
from app.schemas.collection import CollectionCreate


def get_collection(db: Session, collection_id: int, user_id: int | None = None):
    query = db.query(Collection).filter(Collection.id == collection_id)
    if user_id is not None:
        query = query.filter(Collection.user_id == user_id)
    return query.first()


def get_collections(db: Session, skip: int = 0, limit: int = 100, user_id: int | None = None):
    query = db.query(Collection)
    if user_id is not None:
        query = query.filter(Collection.user_id == user_id)
    return query.order_by(Collection.id.desc()).offset(skip).limit(limit).all()


def create_collection(db: Session, col: CollectionCreate, user_id: int | None = None):
    db_col = Collection(**col.model_dump(), user_id=user_id)
    db.add(db_col)
    db.commit()
    db.refresh(db_col)
    return db_col


def delete_collection(db: Session, collection_id: int, user_id: int | None = None):
    db_col = get_collection(db, collection_id, user_id=user_id)
    if db_col:
        db.delete(db_col)
        db.commit()
    return db_col


def get_collection_results(db: Session, collection_id: int, user_id: int | None = None, skip: int = 0, limit: int = 200):
    if not get_collection(db, collection_id, user_id=user_id):
        return None
    from app.models.collection_result import CollectionResult
    return (
        db.query(CollectionResult)
        .filter(CollectionResult.collection_id == collection_id)
        .order_by(CollectionResult.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def run_collection(db: Session, collection_id: int, user_id: int | None = None, sources: list[str] | None = None):
    from app.services.collection_runner import run_collection_job
    db_col = get_collection(db, collection_id, user_id=user_id)
    if not db_col:
        return None
    return run_collection_job(db, db_col, sources=sources)
