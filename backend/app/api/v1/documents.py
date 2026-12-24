from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.dependencies import get_current_user
from app.services import document_service, note_service, search_service
from app.schemas.document import (
    DocumentCreate, DocumentUpdate, DocumentOut, DocumentSearchResult,
)
from app.schemas.note import NoteCreate, NoteUpdate, NoteOut
from app.websocket.events import notify_new_document

router = APIRouter()


@router.get("/", response_model=List[DocumentOut])
def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return document_service.get_documents(db, skip=skip, limit=limit, user_id=current_user.get("id"))


@router.get("/search", response_model=DocumentSearchResult)
def search_documents(
    q: str = "",
    source: Optional[str] = None,
    category: Optional[str] = None,
    favorite: Optional[bool] = None,
    archived: Optional[bool] = None,
    read_status: Optional[bool] = None,
    sort: str = Query("pertinence", pattern="^(validite|pertinence|region|recent)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    total, items = search_service.search_documents(
        db,
        query=q,
        user_id=current_user.get("id"),
        source=source,
        category=category,
        favorite=favorite,
        archived=archived,
        read_status=read_status,
        sort=sort,
        skip=skip,
        limit=limit,
    )
    return {"total": total, "items": items}


@router.post("/", response_model=DocumentOut)
def create_document(
    doc: DocumentCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    created = document_service.create_document(db, doc, user_id=current_user.get("id"))
    if not created:
        raise HTTPException(status_code=409, detail="Document deja existant")
    background_tasks.add_task(notify_new_document, created.user_id, created.title)
    return created


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    doc = document_service.get_document(db, document_id, user_id=current_user.get("id"))
    if not doc:
        raise HTTPException(status_code=404, detail="Document non trouve")
    return doc


@router.put("/{document_id}", response_model=DocumentOut)
def update_document(document_id: int, doc: DocumentUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    user_id = current_user.get("id")
    if not document_service.get_document(db, document_id, user_id=user_id):
        raise HTTPException(status_code=404, detail="Document non trouve")
    updated = document_service.update_document(db, document_id, doc, user_id=user_id)
    if not updated:
        raise HTTPException(status_code=409, detail="Conflit de donnees")
    return updated


@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    user_id = current_user.get("id")
    db_doc = document_service.get_document(db, document_id, user_id=user_id)
    if not db_doc:
        raise HTTPException(status_code=404, detail="Document non trouve")
    document_service.delete_document(db, document_id, user_id=user_id)
    return {"ok": True}


# --- Notes ---

@router.get("/{document_id}/notes", response_model=List[NoteOut])
def list_notes(
    document_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    notes = note_service.get_notes(db, document_id, user_id=current_user.get("id"), skip=skip, limit=limit)
    if notes is None:
        raise HTTPException(status_code=404, detail="Document non trouve")
    return notes


@router.post("/{document_id}/notes", response_model=NoteOut)
def create_note(document_id: int, note: NoteCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    created = note_service.create_note(db, document_id, note, user_id=current_user.get("id"))
    if not created:
        raise HTTPException(status_code=404, detail="Document non trouve")
    return created


@router.put("/{document_id}/notes/{note_id}", response_model=NoteOut)
def update_note(document_id: int, note_id: int, note: NoteUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    if note.content is None:
        raise HTTPException(status_code=422, detail="Contenu requis")
    updated = note_service.update_note(db, document_id, note_id, note.content, user_id=current_user.get("id"))
    if not updated:
        raise HTTPException(status_code=404, detail="Note non trouvee")
    return updated


@router.delete("/{document_id}/notes/{note_id}")
def delete_note(document_id: int, note_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    deleted = note_service.delete_note(db, document_id, note_id, user_id=current_user.get("id"))
    if not deleted:
        raise HTTPException(status_code=404, detail="Note non trouvee")
    return {"ok": True}
