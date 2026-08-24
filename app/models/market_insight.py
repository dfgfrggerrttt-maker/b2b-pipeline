"""Market Insight model"""

from sqlalchemy import Column, Integer, String, Float, Index, DateTime, JSON
from app.database.base import Base, TimestampMixin


class MarketInsight(Base, TimestampMixin):
    __tablename__ = "market_insights"
    
    __table_args__ = (Index('idx_minsight_type', 'insight_type'),)
    
    id = Column(Integer, primary_key=True, index=True)
    insight_type = Column(String(50), nullable=False, index=True)
    segment_type = Column(String(50), index=True)
    segment_value = Column(String(100), index=True)
    
    period_start = Column(DateTime(timezone=True), nullable=False)
    period_end = Column(DateTime(timezone=True), nullable=False)
    
    total_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    conversion_rate = Column(Float, default=0)
    average_value = Column(Float, default=0)
    total_revenue = Column(Float, default=0)
    
    rank = Column(Integer)
    metrics_data = Column(JSON)
    insight_metadata = Column(JSON)
