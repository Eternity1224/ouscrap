from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.services import export_service
from app.models.document import Document
from app.services.offer_lifecycle_service import process_offer_lifecycle

router = APIRouter()


def _user_documents(db: Session, user_id: int | None, skip: int, limit: int):
    process_offer_lifecycle(db)
    q = db.query(Document).filter(Document.archived.is_(False))
    if user_id is not None:
        q = q.filter(Document.user_id == user_id)
    return q.offset(skip).limit(limit).all()


@router.get("/csv")
def export_csv(
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    docs = _user_documents(db, current_user.get("id"), skip, limit)
    return Response(
        content=export_service.export_csv(docs),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="documents.csv"'},
    )


@router.get("/json")
def export_json(
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    docs = _user_documents(db, current_user.get("id"), skip, limit)
    return Response(
        content=export_service.export_json(docs),
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="documents.json"'},
    )
