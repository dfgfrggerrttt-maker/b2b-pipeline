"""Outreach Sequence model"""

from sqlalchemy import Column, Integer, String, Boolean, Text, Index, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class OutreachSequence(Base, TimestampMixin):
    __tablename__ = "outreach_sequences"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    steps = Column(JSON, nullable=False, default=list)
    
    stop_on_reply = Column(Boolean, default=True)
    stop_on_opt_out = Column(Boolean, default=True)
    stop_on_won = Column(Boolean, default=True)
    stop_on_lost = Column(Boolean, default=True)
    
    is_active = Column(Boolean, default=True, nullable=False)
    is_system = Column(Boolean, default=False)
    sequence_metadata = Column(JSON)
    
    campaigns = relationship("Campaign", back_populates="sequence")
    followups = relationship("Followup", back_populates="sequence")
