from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class NoteCreate(BaseModel):
    content: str


class NoteUpdate(BaseModel):
    content: Optional[str] = None


class NoteOut(BaseModel):
    id: int
    document_id: int
    content: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
