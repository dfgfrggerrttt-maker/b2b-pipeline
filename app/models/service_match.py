"""Service Match model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Index, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class ServiceMatch(Base, TimestampMixin):
    __tablename__ = "service_matches"
    
    __table_args__ = (
        Index('idx_smatch_lead', 'lead_id'),
        Index('idx_smatch_service', 'service_id'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    service_id = Column(Integer, ForeignKey("services.id", ondelete="CASCADE"), nullable=False, index=True)
    
    rank = Column(Integer, nullable=False)
    match_score = Column(Float, nullable=False)
    is_recommended = Column(Boolean, default=False)
    
    match_reasons = Column(JSON)
    estimated_price = Column(Float)
    recommended_price = Column(Float)
    estimated_roi = Column(Float)
    estimated_monthly_saving = Column(Float)
    estimated_monthly_revenue = Column(Float)
    
    match_metadata = Column(JSON)
    
    lead = relationship("Lead", back_populates="service_matches")
    service = relationship("Service", backref="service_matches")
