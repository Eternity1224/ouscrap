from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.category import Category
from app.schemas.category import CategoryCreate


def get_category(db: Session, category_id: int, user_id: int | None = None):
    query = db.query(Category).filter(Category.id == category_id)
    if user_id is not None:
        query = query.filter(Category.user_id == user_id)
    return query.first()


def get_categories(db: Session, skip: int = 0, limit: int = 100, user_id: int | None = None):
    query = db.query(Category)
    if user_id is not None:
        query = query.filter(Category.user_id == user_id)
    return query.offset(skip).limit(limit).all()


def create_category(db: Session, cat: CategoryCreate, user_id: int | None = None):
    db_cat = Category(**cat.model_dump(), user_id=user_id)
    db.add(db_cat)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    db.refresh(db_cat)
    return db_cat


def update_category(db: Session, category_id: int, data: dict, user_id: int | None = None):
    db_cat = get_category(db, category_id, user_id=user_id)
    if not db_cat:
        return None
    for key, value in data.items():
        if value is not None:
            setattr(db_cat, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return False
    db.refresh(db_cat)
    return db_cat


def delete_category(db: Session, category_id: int, user_id: int | None = None):
    db_cat = get_category(db, category_id, user_id=user_id)
    if db_cat:
        db.delete(db_cat)
        db.commit()
    return db_cat
