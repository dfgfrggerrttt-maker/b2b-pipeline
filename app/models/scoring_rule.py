"""Scoring Rule model"""

from sqlalchemy import Column, Integer, String, Float, Boolean, Index, JSON
from app.database.base import Base, TimestampMixin


class ScoringRule(Base, TimestampMixin):
    __tablename__ = "scoring_rules"
    
    __table_args__ = (Index('idx_srule_name', 'name'),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(500))
    
    problem_severity_weight = Column(Float, default=20.0)
    company_size_weight = Column(Float, default=8.0)
    industry_weight = Column(Float, default=10.0)
    country_weight = Column(Float, default=5.0)
    digital_readiness_weight = Column(Float, default=15.0)
    estimated_budget_weight = Column(Float, default=10.0)
    roi_weight = Column(Float, default=12.0)
    data_quality_weight = Column(Float, default=5.0)
    service_fit_weight = Column(Float, default=8.0)
    buying_signals_weight = Column(Float, default=5.0)
    previous_interaction_weight = Column(Float, default=2.0)
    
    hot_threshold = Column(Integer, default=90)
    warm_threshold = Column(Integer, default=70)
    medium_threshold = Column(Integer, default=40)
    
    is_active = Column(Boolean, default=True, nullable=False)
    is_default = Column(Boolean, default=False)
    
    rule_metadata = Column(JSON)
    
    def get_weights(self) -> dict:
        return {
            "problem_severity": self.problem_severity_weight,
            "company_size": self.company_size_weight,
            "industry": self.industry_weight,
            "country": self.country_weight,
            "digital_readiness": self.digital_readiness_weight,
            "estimated_budget": self.estimated_budget_weight,
            "roi": self.roi_weight,
            "data_quality": self.data_quality_weight,
            "service_fit": self.service_fit_weight,
            "buying_signals": self.buying_signals_weight,
            "previous_interaction": self.previous_interaction_weight,
        }
    
    def total_weight(self) -> float:
        return sum(self.get_weights().values())
    
    def is_valid(self) -> bool:
        return abs(self.total_weight() - 100.0) < 0.01
