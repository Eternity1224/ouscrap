from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_user
from app.services import keyword_service
from app.schemas.keyword import KeywordCreate, KeywordUpdate, KeywordOut

router = APIRouter()


@router.get("/", response_model=List[KeywordOut])
def list_keywords(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return keyword_service.get_keywords(db, skip=skip, limit=limit, user_id=current_user.get("id"))


@router.post("/", response_model=KeywordOut)
def create_keyword(kw: KeywordCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    created = keyword_service.create_keyword(db, kw, user_id=current_user.get("id"))
    if not created:
        raise HTTPException(status_code=409, detail="Mot-cle deja existant")
    return created


@router.get("/{keyword_id}", response_model=KeywordOut)
def get_keyword(keyword_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    kw = keyword_service.get_keyword(db, keyword_id, user_id=current_user.get("id"))
    if not kw:
        raise HTTPException(status_code=404, detail="Mot-cle non trouve")
    return kw


@router.put("/{keyword_id}", response_model=KeywordOut)
def update_keyword(keyword_id: int, kw: KeywordUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    updated = keyword_service.update_keyword(
        db, keyword_id, kw.model_dump(exclude_unset=True), user_id=current_user.get("id")
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Mot-cle non trouve")
    if updated is False:
        raise HTTPException(status_code=409, detail="Mot-cle deja existant")
    return updated


@router.delete("/{keyword_id}")
def delete_keyword(keyword_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    deleted = keyword_service.delete_keyword(db, keyword_id, user_id=current_user.get("id"))
    if not deleted:
        raise HTTPException(status_code=404, detail="Mot-cle non trouve")
    return {"ok": True}
