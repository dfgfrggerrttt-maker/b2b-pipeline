"""Deliverable model"""

from sqlalchemy import Column, Integer, String, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Deliverable(Base, TimestampMixin):
    __tablename__ = "deliverables"
    
    __table_args__ = (
        Index('idx_del_client', 'client_id'),
        Index('idx_del_status', 'status'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="CASCADE"), nullable=False)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True)
    
    title = Column(String(255), nullable=False)
    description = Column(Text)
    deliverable_type = Column(String(50), nullable=False)
    
    status = Column(String(30), default="pending", nullable=False)
    due_date = Column(DateTime(timezone=True))
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    progress_percentage = Column(Integer, default=0)
    files = Column(JSON, default=list)
    notes = Column(Text)
    deliverable_metadata = Column(JSON)
    
    client = relationship("Client", back_populates="deliverables")
    subscription = relationship("Subscription", back_populates="deliverables")
