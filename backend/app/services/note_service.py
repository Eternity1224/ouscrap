from sqlalchemy.orm import Session

from app.models.document_note import DocumentNote
from app.schemas.note import NoteCreate
from app.services import document_service
from app.utils.text_cleaner import clean_scraped_text


def get_note(db: Session, document_id: int, note_id: int, user_id: int | None = None):
    if not document_service.get_document(db, document_id, user_id=user_id):
        return None
    return (
        db.query(DocumentNote)
        .filter(DocumentNote.id == note_id, DocumentNote.document_id == document_id)
        .first()
    )


def get_notes(db: Session, document_id: int, user_id: int | None = None, skip: int = 0, limit: int = 100):
    if not document_service.get_document(db, document_id, user_id=user_id):
        return None
    return (
        db.query(DocumentNote)
        .filter(DocumentNote.document_id == document_id)
        .order_by(DocumentNote.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_note(db: Session, document_id: int, note: NoteCreate, user_id: int | None = None):
    if not document_service.get_document(db, document_id, user_id=user_id):
        return None
    db_note = DocumentNote(document_id=document_id, content=clean_scraped_text(note.content))
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note


def update_note(db: Session, document_id: int, note_id: int, content: str, user_id: int | None = None):
    db_note = get_note(db, document_id, note_id, user_id=user_id)
    if not db_note:
        return None
    db_note.content = clean_scraped_text(content)
    db.commit()
    db.refresh(db_note)
    return db_note


def delete_note(db: Session, document_id: int, note_id: int, user_id: int | None = None):
    db_note = get_note(db, document_id, note_id, user_id=user_id)
    if db_note:
        db.delete(db_note)
        db.commit()
    return db_note
