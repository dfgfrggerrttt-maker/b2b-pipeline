"""Message model"""

from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Message(Base, TimestampMixin):
    __tablename__ = "messages"
    
    __table_args__ = (
        Index('idx_msg_lead', 'lead_id'),
        Index('idx_msg_status', 'status'),
        Index('idx_msg_channel', 'channel'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(String(50), unique=True, nullable=False, index=True)
    
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="SET NULL"), nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id", ondelete="SET NULL"), nullable=True)
    template_id = Column(Integer, ForeignKey("message_templates.id", ondelete="SET NULL"), nullable=True)
    
    channel = Column(String(20), nullable=False)
    stage = Column(String(30), nullable=False)
    subject = Column(String(255))
    body = Column(Text, nullable=False)
    
    recipient_name = Column(String(255))
    recipient_contact = Column(String(255), nullable=False)
    recipient_type = Column(String(20), default="company")
    
    status = Column(String(30), default="draft", nullable=False)
    approval_status = Column(String(20), default="pending")
    approved_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_at = Column(DateTime(timezone=True))
    rejection_reason = Column(Text)
    
    scheduled_at = Column(DateTime(timezone=True))
    sent_at = Column(DateTime(timezone=True))
    delivered_at = Column(DateTime(timezone=True))
    read_at = Column(DateTime(timezone=True))
    replied_at = Column(DateTime(timezone=True))
    
    provider_used = Column(String(50))
    provider_message_id = Column(String(255))
    provider_response = Column(JSON)
    
    retry_count = Column(Integer, default=0)
    error_message = Column(Text)
    
    personalization_data = Column(JSON)
    message_metadata = Column(JSON)
    
    lead = relationship("Lead", back_populates="messages")
    company = relationship("Company", backref="messages")
    campaign = relationship("Campaign", back_populates="messages")
    template = relationship("MessageTemplate", back_populates="messages")
    followups = relationship("Followup", back_populates="message")
