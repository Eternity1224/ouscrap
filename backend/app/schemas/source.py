from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class SourceBase(BaseModel):
    name: str
    url: str
    type: str
    active: Optional[bool] = True

class SourceCreate(SourceBase):
    pass

class SourceOut(SourceBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
