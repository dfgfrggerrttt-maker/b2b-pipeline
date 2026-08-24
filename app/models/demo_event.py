"""Demo Event model"""

from sqlalchemy import Column, Integer, String, ForeignKey, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class DemoEvent(Base):
    __tablename__ = "demo_events"
    
    __table_args__ = (
        Index('idx_devent_demo', 'demo_id'),
        Index('idx_devent_type', 'event_type'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    demo_id = Column(Integer, ForeignKey("demos.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(50), nullable=False)
    event_data = Column(JSON, default=dict)
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    referrer = Column(String(500))
    country = Column(String(10))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    demo = relationship("Demo", back_populates="events")
