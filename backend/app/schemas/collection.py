from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class CollectionBase(BaseModel):
    status: Optional[str] = "pending"

class CollectionCreate(CollectionBase):
    pass

class CollectionOut(CollectionBase):
    id: int
    results_count: int
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class CollectionRunRequest(BaseModel):
    # La collecte s'appuie sur les mots-cles actifs et les categories de l'utilisateur.
    sources: Optional[list[str]] = None

class CollectionResultOut(BaseModel):
    id: int
    collection_id: int
    document_id: Optional[int] = None
    title: str
    url: str
    source: str
    status: str
    model_config = ConfigDict(from_attributes=True)
