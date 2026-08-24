"""Pricing Rule model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, Index, JSON
from app.database.base import Base, TimestampMixin


class PricingRule(Base, TimestampMixin):
    __tablename__ = "pricing_rules"
    
    __table_args__ = (Index('idx_prule_name', 'name'),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(500))
    
    service_code = Column(String(50), index=True)
    country_code = Column(String(3), index=True)
    industry_code = Column(String(50), index=True)
    
    hot_lead_multiplier = Column(Float, default=1.15)
    warm_lead_multiplier = Column(Float, default=1.0)
    medium_lead_multiplier = Column(Float, default=0.9)
    low_lead_multiplier = Column(Float, default=0.8)
    
    max_discount_percentage = Column(Float, default=30.0)
    min_price_percentage = Column(Float, default=50.0)
    
    priority = Column(Integer, default=0)
    is_active = Column(Boolean, default=True, nullable=False)
    is_default = Column(Boolean, default=False)
    
    rule_metadata = Column(JSON)
    
    def get_multiplier_for_score_category(self, category: str) -> float:
        multipliers = {
            "HOT": self.hot_lead_multiplier,
            "WARM": self.warm_lead_multiplier,
            "MEDIUM": self.medium_lead_multiplier,
            "LOW": self.low_lead_multiplier,
        }
        return multipliers.get(category, 1.0)
