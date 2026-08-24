"""Lead Score model"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, Index, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class LeadScore(Base, TimestampMixin):
    __tablename__ = "lead_scores"
    
    __table_args__ = (Index('idx_lscore_lead', 'lead_id'),)
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    
    total_score = Column(Integer, nullable=False)
    score_category = Column(String(20), nullable=False)
    
    problem_severity_score = Column(Integer, default=0)
    company_size_score = Column(Integer, default=0)
    industry_score = Column(Integer, default=0)
    country_score = Column(Integer, default=0)
    digital_readiness_score = Column(Integer, default=0)
    estimated_budget_score = Column(Integer, default=0)
    roi_score = Column(Integer, default=0)
    data_quality_score = Column(Integer, default=0)
    service_fit_score = Column(Integer, default=0)
    buying_signals_score = Column(Integer, default=0)
    previous_interaction_score = Column(Integer, default=0)
    
    weights_used = Column(JSON)
    scoring_metadata = Column(JSON)
    scoring_version = Column(String(20), default="1.0")
    
    lead = relationship("Lead", back_populates="scores")
