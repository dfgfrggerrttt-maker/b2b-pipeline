"""Industry schemas"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class IndustryResponse(BaseModel):
    id: int
    code: str
    name_en: str
    name_ar: str
    description: Optional[str] = None
    country_id: Optional[int] = None
    is_active: bool
    priority: int
    created_at: datetime
    
    class Config:
        from_attributes = True
