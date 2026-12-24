from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime


class DocumentBase(BaseModel):
    title: str
    original_url: str
    source: str
    publication_date: Optional[datetime] = None
    deadline: Optional[datetime] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    language: Optional[str] = "fr"
    category: Optional[str] = None
    region: Optional[str] = None
    keywords_detected: Optional[str] = None
    relevance_score: Optional[float] = 0.0
    read_status: Optional[bool] = False
    archived: Optional[bool] = False
    favorite: Optional[bool] = False


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    category: Optional[str] = None
    read_status: Optional[bool] = None
    archived: Optional[bool] = None
    favorite: Optional[bool] = None
    deadline: Optional[datetime] = None
    region: Optional[str] = None


class DocumentOut(DocumentBase):
    id: int
    user_id: Optional[int] = None
    collection_date: datetime
    archived_at: Optional[datetime] = None
    validity_status: str = "unknown"
    model_config = ConfigDict(from_attributes=True)

class DocumentSearchResult(BaseModel):
    total: int
    items: List[DocumentOut] = []
