"""Analytics Event model"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, Index, DateTime, JSON
from sqlalchemy.sql import func
from app.database.base import Base


class AnalyticsEvent(Base):
    __tablename__ = "analytics_events"
    
    __table_args__ = (
        Index('idx_aevent_type', 'event_type'),
        Index('idx_aevent_created', 'created_at'),
        Index('idx_aevent_country', 'country_code'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    entity_type = Column(String(50), index=True)
    entity_id = Column(String(100), index=True)
    
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    country_code = Column(String(3), index=True)
    industry_code = Column(String(50), index=True)
    service_code = Column(String(50), index=True)
    score_category = Column(String(20))
    channel = Column(String(20))
    
    monetary_value = Column(Float)
    numeric_value = Column(Float)
    event_data = Column(JSON)
    
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
