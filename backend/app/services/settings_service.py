from sqlalchemy.orm import Session
from app.models.user_settings import UserSettings


def get_setting(db: Session, key: str, user_id: int | None = None):
    q = db.query(UserSettings).filter(UserSettings.key == key)
    if user_id is not None:
        q = q.filter(UserSettings.user_id == user_id)
    return q.first()


def get_settings(db: Session, skip: int = 0, limit: int = 100, user_id: int | None = None):
    q = db.query(UserSettings)
    if user_id is not None:
        q = q.filter(UserSettings.user_id == user_id)
    return q.offset(skip).limit(limit).all()


def update_setting(db: Session, key: str, value, user_id: int | None = None):
    db_setting = get_setting(db, key, user_id=user_id)
    if not db_setting:
        return None
    db_setting.value = value
    db.commit()
    db.refresh(db_setting)
    return db_setting


def delete_setting(db: Session, key: str, user_id: int | None = None):
    db_setting = get_setting(db, key, user_id=user_id)
    if db_setting:
        db.delete(db_setting)
        db.commit()
    return db_setting
