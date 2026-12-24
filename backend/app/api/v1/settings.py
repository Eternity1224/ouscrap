from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user_settings import UserSettings
from app.services import settings_service
from app.schemas.settings import SettingCreate, SettingUpdate, SettingOut

router = APIRouter()


@router.get("/", response_model=List[SettingOut])
def list_settings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return settings_service.get_settings(db, skip=skip, limit=limit, user_id=current_user.get("id"))


@router.post("/", response_model=SettingOut)
def create_setting(setting: SettingCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    user_id = current_user.get("id")
    if settings_service.get_setting(db, setting.key, user_id=user_id):
        raise HTTPException(status_code=409, detail="Cle de reglage deja utilisee")
    db_setting = UserSettings(**setting.model_dump(), user_id=user_id)
    db.add(db_setting)
    try:
        db.commit()
        db.refresh(db_setting)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Cle de reglage deja utilisee")
    return db_setting


@router.get("/{key}", response_model=SettingOut)
def get_setting(key: str, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    setting = settings_service.get_setting(db, key, user_id=current_user.get("id"))
    if not setting:
        raise HTTPException(status_code=404, detail="Reglage non trouve")
    return setting


@router.put("/{key}", response_model=SettingOut)
def update_setting(key: str, payload: SettingUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    updated = settings_service.update_setting(db, key, payload.value, user_id=current_user.get("id"))
    if not updated:
        raise HTTPException(status_code=404, detail="Reglage non trouve")
    return updated


@router.delete("/{key}")
def delete_setting(key: str, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    deleted = settings_service.delete_setting(db, key, user_id=current_user.get("id"))
    if not deleted:
        raise HTTPException(status_code=404, detail="Reglage non trouve")
    return {"ok": True}
