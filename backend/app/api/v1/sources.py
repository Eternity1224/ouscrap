from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.services import source_service
from app.schemas.source import SourceCreate, SourceOut

router = APIRouter()


@router.get("/", response_model=List[SourceOut])
def list_sources(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    only_active: bool = False,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return source_service.get_sources(db, skip=skip, limit=limit, only_active=only_active)


@router.post("/", response_model=SourceOut)
def create_source(source: SourceCreate, db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    created = source_service.create_source(db, source)
    if not created:
        raise HTTPException(status_code=409, detail="Source deja existante")
    return created


@router.get("/{source_id}", response_model=SourceOut)
def get_source(source_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    src = source_service.get_source(db, source_id)
    if not src:
        raise HTTPException(status_code=404, detail="Source non trouvee")
    return src


@router.post("/{source_id}", response_model=SourceOut)
def update_source_post(source_id: int, source: SourceCreate, db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    updated = source_service.update_source(db, source_id, source.model_dump())
    if updated is None:
        raise HTTPException(status_code=404, detail="Source non trouvee")
    if updated is False:
        raise HTTPException(status_code=409, detail="Source deja existante")
    return updated


@router.delete("/{source_id}")
def delete_source(source_id: int, db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    deleted = source_service.delete_source(db, source_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Source non trouvee")
    return {"ok": True}
