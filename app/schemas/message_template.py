"""Message Template schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime


class MessageTemplateCreate(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    channel: str
    stage: str
    subject: Optional[str] = None
    body: str
    placeholders: Optional[List[str]] = []
    target_industries: Optional[List[str]] = []
    target_score_categories: Optional[List[str]] = []
    
    @field_validator('channel')
    @classmethod
    def validate_channel(cls, v):
        allowed = ['email', 'whatsapp', 'sms', 'manual']
        if v not in allowed:
            raise ValueError(f'Channel must be one of: {", ".join(allowed)}')
        return v
    
    @field_validator('stage')
    @classmethod
    def validate_stage(cls, v):
        allowed = ['initial', 'followup_1', 'followup_2', 'value_message', 'final']
        if v not in allowed:
            raise ValueError(f'Stage must be one of: {", ".join(allowed)}')
        return v


class MessageTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    is_active: Optional[bool] = None


class MessageTemplateResponse(BaseModel):
    id: int
    code: str
    name: str
    description: Optional[str] = None
    channel: str
    stage: str
    subject: Optional[str] = None
    body: str
    is_active: bool
    is_system: bool
    priority: int
    usage_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
