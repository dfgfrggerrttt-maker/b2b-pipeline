"""Campaign model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin, SoftDeleteMixin


class Campaign(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "campaigns"
    
    __table_args__ = (
        Index('idx_camp_name', 'name'),
        Index('idx_camp_status', 'status'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    channel = Column(String(20), nullable=False)
    target_score_categories = Column(JSON, default=list)
    target_industries = Column(JSON, default=list)
    target_countries = Column(JSON, default=list)
    
    sequence_id = Column(Integer, ForeignKey("outreach_sequences.id", ondelete="SET NULL"), nullable=True)
    
    daily_send_limit = Column(Integer, default=50)
    rate_limit_per_hour = Column(Integer, default=10)
    requires_approval = Column(Boolean, default=True, nullable=False)
    
    status = Column(String(20), default="draft", nullable=False)
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    
    total_leads = Column(Integer, default=0)
    messages_sent = Column(Integer, default=0)
    messages_delivered = Column(Integer, default=0)
    messages_read = Column(Integer, default=0)
    messages_replied = Column(Integer, default=0)
    messages_failed = Column(Integer, default=0)
    
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    campaign_metadata = Column(JSON)
    
    sequence = relationship("OutreachSequence", back_populates="campaigns")
    owner = relationship("User", back_populates="owned_campaigns")
    messages = relationship("Message", back_populates="campaign")
    followups = relationship("Followup", back_populates="campaign")
