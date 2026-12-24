from pydantic import BaseModel, ConfigDict
from typing import Optional

class SettingBase(BaseModel):
    key: str
    value: Optional[str] = None

class SettingCreate(SettingBase):
    pass

class SettingOut(SettingBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class SettingUpdate(BaseModel):
    value: Optional[str] = None
