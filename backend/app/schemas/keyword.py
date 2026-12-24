from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class KeywordBase(BaseModel):
    term: str
    category: Optional[str] = None
    mandatory: Optional[bool] = False
    excluded: Optional[bool] = False
    active: Optional[bool] = True

class KeywordCreate(KeywordBase):
    pass

class KeywordOut(KeywordBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class KeywordUpdate(BaseModel):
    term: Optional[str] = None
    category: Optional[str] = None
    mandatory: Optional[bool] = None
    excluded: Optional[bool] = None
    active: Optional[bool] = None
