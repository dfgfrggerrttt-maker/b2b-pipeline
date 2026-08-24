"""Setting schemas"""

from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class SettingResponse(BaseModel):
    id: int
    key: str
    value: Any
    value_type: str
    description: Optional[str] = None
    category: str
    is_public: bool
    is_editable: bool
    updated_at: datetime
    
    class Config:
        from_attributes = True


class SettingUpdate(BaseModel):
    value: Any
