"""Campaign schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime


class CampaignBase(BaseModel):
    name: str
    description: Optional[str] = None
    channel: str
    target_score_categories: Optional[List[str]] = []
    target_industries: Optional[List[str]] = []
    target_countries: Optional[List[str]] = []
    sequence_id: Optional[int] = None
    daily_send_limit: int = 50
    rate_limit_per_hour: int = 10
    requires_approval: bool = True
    
    @field_validator('channel')
    @classmethod
    def validate_channel(cls, v):
        allowed = ['email', 'whatsapp', 'sms', 'manual']
        if v not in allowed:
            raise ValueError(f'Channel must be one of: {", ".join(allowed)}')
        return v


class CampaignCreate(CampaignBase):
    pass


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    daily_send_limit: Optional[int] = None
    requires_approval: Optional[bool] = None
    status: Optional[str] = None


class CampaignResponse(BaseModel):
    id: int
    campaign_id: str
    name: str
    description: Optional[str] = None
    channel: str
    target_score_categories: List[str] = []
    target_industries: List[str] = []
    daily_send_limit: int
    requires_approval: bool
    status: str
    total_leads: int
    messages_sent: int
    messages_replied: int
    owner_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
