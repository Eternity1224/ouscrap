from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_user
from app.services import category_service
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryOut

router = APIRouter()


@router.get("/", response_model=List[CategoryOut])
def list_categories(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return category_service.get_categories(db, skip=skip, limit=limit, user_id=current_user.get("id"))


@router.post("/", response_model=CategoryOut)
def create_category(cat: CategoryCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    created = category_service.create_category(db, cat, user_id=current_user.get("id"))
    if not created:
        raise HTTPException(status_code=409, detail="Categorie deja existante")
    return created


@router.get("/{category_id}", response_model=CategoryOut)
def get_category(category_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    cat = category_service.get_category(db, category_id, user_id=current_user.get("id"))
    if not cat:
        raise HTTPException(status_code=404, detail="Categorie non trouvee")
    return cat


@router.put("/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, cat: CategoryUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    updated = category_service.update_category(
        db, category_id, cat.model_dump(exclude_unset=True), user_id=current_user.get("id")
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Categorie non trouvee")
    if updated is False:
        raise HTTPException(status_code=409, detail="Categorie deja existante")
    return updated


@router.delete("/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    deleted = category_service.delete_category(db, category_id, user_id=current_user.get("id"))
    if not deleted:
        raise HTTPException(status_code=404, detail="Categorie non trouvee")
    return {"ok": True}
