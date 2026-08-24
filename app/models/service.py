"""Service model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, Text, Index, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin, SoftDeleteMixin


class Service(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "services"
    
    __table_args__ = (
        Index('idx_service_code', 'code'),
        Index('idx_service_category', 'category'),
        Index('idx_service_active', 'is_active'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(String(50), unique=True, nullable=False, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    
    name = Column(String(255), nullable=False)
    name_ar = Column(String(255))
    description = Column(Text)
    description_ar = Column(Text)
    category = Column(String(50), nullable=False, index=True)
    
    target_industries = Column(JSON, default=list)
    target_countries = Column(JSON, default=list)
    problems_solved = Column(JSON, default=list)
    features = Column(JSON, default=list)
    
    base_price = Column(Float, nullable=False)
    minimum_price = Column(Float, nullable=False)
    maximum_price = Column(Float, nullable=False)
    monthly_price = Column(Float)
    currency = Column(String(3), default="USD")
    
    implementation_days = Column(Integer, default=14)
    complexity = Column(String(20), default="medium")
    
    demo_template = Column(String(100))
    roi_model = Column(JSON)
    pitch_templates = Column(JSON)
    
    is_active = Column(Boolean, default=True, nullable=False)
    priority = Column(Integer, default=0)
    
    service_metadata = Column(JSON)
    
    leads = relationship("Lead", back_populates="matched_service")
    proposals = relationship("Proposal", back_populates="service")
    subscriptions = relationship("Subscription", back_populates="service")
    
    def get_features_list(self) -> list:
        return self.features if isinstance(self.features, list) else []
    
    def get_target_industries_list(self) -> list:
        return self.target_industries if isinstance(self.target_industries, list) else []
