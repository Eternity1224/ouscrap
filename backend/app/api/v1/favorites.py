from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_user
from app.models.document import Document
from app.schemas.document import DocumentOut
from app.services.offer_lifecycle_service import process_offer_lifecycle

router = APIRouter()


@router.get("/", response_model=List[DocumentOut])
def list_favorites(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    process_offer_lifecycle(db)
    return (
        db.query(Document)
        .filter(
            Document.favorite.is_(True),
            Document.user_id == current_user.get("id"),
            Document.archived.is_(False),
        )
        .offset(skip)
        .limit(limit)
        .all()
    )
