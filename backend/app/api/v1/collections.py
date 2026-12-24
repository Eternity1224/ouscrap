from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_user
from app.scrapers.registry import REGISTRY
from app.services import collection_service
from app.schemas.collection import (
    CollectionCreate, CollectionOut, CollectionRunRequest, CollectionResultOut,
)

router = APIRouter()


@router.get("/", response_model=List[CollectionOut])
def list_collections(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return collection_service.get_collections(db, skip=skip, limit=limit, user_id=current_user.get("id"))


@router.post("/", response_model=CollectionOut)
def create_collection(col: CollectionCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return collection_service.create_collection(db, col, user_id=current_user.get("id"))


@router.post("/run", response_model=CollectionOut)
def run_collection_now(payload: CollectionRunRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    user_id = current_user.get("id")
    if payload.sources:
        unknown = [s for s in payload.sources if s not in REGISTRY]
        if unknown:
            raise HTTPException(status_code=400, detail=f"Sources inconnues : {', '.join(unknown)}")
    col = collection_service.create_collection(
        db, CollectionCreate(status="pending"), user_id=user_id
    )
    return collection_service.run_collection(db, col.id, user_id=user_id, sources=payload.sources)


@router.get("/{collection_id}", response_model=CollectionOut)
def get_collection(collection_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    col = collection_service.get_collection(db, collection_id, user_id=current_user.get("id"))
    if not col:
        raise HTTPException(status_code=404, detail="Collection non trouvee")
    return col


@router.get("/{collection_id}/results", response_model=List[CollectionResultOut])
def get_collection_results(
    collection_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    results = collection_service.get_collection_results(
        db, collection_id, user_id=current_user.get("id"), skip=skip, limit=limit
    )
    if results is None:
        raise HTTPException(status_code=404, detail="Collection non trouvee")
    return results


@router.delete("/{collection_id}")
def delete_collection(collection_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    deleted = collection_service.delete_collection(db, collection_id, user_id=current_user.get("id"))
    if not deleted:
        raise HTTPException(status_code=404, detail="Collection non trouvee")
    return {"ok": True}
