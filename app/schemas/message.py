"""Message schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, Dict, Any
from datetime import datetime

from app.core.constants import MessageChannel, MessageStage


class MessageCreate(BaseModel):
    lead_id: Optional[int] = None
    company_id: Optional[int] = None
    campaign_id: Optional[int] = None
    template_id: Optional[int] = None
    channel: str
    stage: str = MessageStage.INITIAL
    subject: Optional[str] = None
    body: str
    recipient_name: Optional[str] = None
    recipient_contact: str
    recipient_type: str = "company"
    requires_approval: bool = True
    scheduled_at: Optional[datetime] = None
    personalization_data: Optional[Dict[str, Any]] = {}
    
    @field_validator('channel')
    @classmethod
    def validate_channel(cls, v):
        allowed = [MessageChannel.EMAIL, MessageChannel.WHATSAPP, MessageChannel.SMS, MessageChannel.MANUAL]
        if v not in allowed:
            raise ValueError(f'Channel must be one of: {", ".join(allowed)}')
        return v
    
    @field_validator('stage')
    @classmethod
    def validate_stage(cls, v):
        allowed = [MessageStage.INITIAL, MessageStage.FOLLOWUP_1, MessageStage.FOLLOWUP_2, MessageStage.VALUE_MESSAGE, MessageStage.FINAL]
        if v not in allowed:
            raise ValueError(f'Stage must be one of: {", ".join(allowed)}')
        return v


class MessageResponse(BaseModel):
    id: int
    message_id: str
    lead_id: Optional[int] = None
    channel: str
    stage: str
    subject: Optional[str] = None
    body: str
    recipient_contact: str
    status: str
    approval_status: str
    sent_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class MessageApprovalRequest(BaseModel):
    approved: bool
    rejection_reason: Optional[str] = None
