"""Country schemas"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CountryResponse(BaseModel):
    id: int
    code: str
    name_en: str
    name_ar: str
    currency: str
    phone_code: str
    timezone: str
    default_language: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
