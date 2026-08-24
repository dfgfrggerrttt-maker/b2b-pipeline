"""Followup model"""

from sqlalchemy import Column, Integer, String, ForeignKey, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Followup(Base, TimestampMixin):
    __tablename__ = "followups"
    
    __table_args__ = (
        Index('idx_fu_lead', 'lead_id'),
        Index('idx_fu_status', 'status'),
        Index('idx_fu_scheduled', 'scheduled_at'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id", ondelete="SET NULL"), nullable=True)
    message_id = Column(Integer, ForeignKey("messages.id", ondelete="SET NULL"), nullable=True)
    sequence_id = Column(Integer, ForeignKey("outreach_sequences.id", ondelete="SET NULL"), nullable=True)
    
    step_number = Column(Integer, nullable=False)
    stage = Column(String(30), nullable=False)
    channel = Column(String(20), nullable=False)
    
    scheduled_at = Column(DateTime(timezone=True), nullable=False)
    sent_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    status = Column(String(20), default="scheduled", nullable=False)
    skip_reason = Column(String(100))
    followup_metadata = Column(JSON)
    
    lead = relationship("Lead", back_populates="followups")
    campaign = relationship("Campaign", back_populates="followups")
    message = relationship("Message", back_populates="followups")
    sequence = relationship("OutreachSequence", back_populates="followups")
