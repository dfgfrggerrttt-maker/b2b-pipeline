"""Followup schemas"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class FollowupResponse(BaseModel):
    id: int
    lead_id: int
    campaign_id: Optional[int] = None
    message_id: Optional[int] = None
    sequence_id: Optional[int] = None
    step_number: int
    stage: str
    channel: str
    scheduled_at: datetime
    sent_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: str
    skip_reason: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class FollowupSkipRequest(BaseModel):
    reason: str
