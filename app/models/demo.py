"""Demo model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Demo(Base, TimestampMixin):
    __tablename__ = "demos"
    
    __table_args__ = (
        Index('idx_demo_token', 'demo_token'),
        Index('idx_demo_lead', 'lead_id'),
        Index('idx_demo_status', 'is_active'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    demo_token = Column(String(64), unique=True, nullable=False, index=True)
    
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="SET NULL"), nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    service_id = Column(Integer, ForeignKey("services.id", ondelete="SET NULL"), nullable=True)
    
    title = Column(String(255), nullable=False)
    description = Column(Text)
    template_type = Column(String(50), default="generic")
    
    company_name = Column(String(255))
    company_industry = Column(String(100))
    company_city = Column(String(100))
    company_country = Column(String(100))
    
    demo_data = Column(JSON, default=dict)
    
    recommended_service_code = Column(String(50))
    recommended_service_name = Column(String(255))
    solution_description = Column(Text)
    key_features = Column(JSON, default=list)
    benefits = Column(JSON, default=list)
    
    estimated_price = Column(Float)
    monthly_price = Column(Float)
    currency = Column(String(3), default="USD")
    
    is_active = Column(Boolean, default=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    view_count = Column(Integer, default=0)
    last_viewed_at = Column(DateTime(timezone=True))
    cta_click_count = Column(Integer, default=0)
    last_cta_click_at = Column(DateTime(timezone=True))
    
    created_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    demo_metadata = Column(JSON, default=dict)
    
    lead = relationship("Lead", back_populates="demos")
    company = relationship("Company", backref="demos")
    service = relationship("Service", backref="demos")
    events = relationship("DemoEvent", back_populates="demo", cascade="all, delete-orphan")
    
    def is_expired(self) -> bool:
        if not self.expires_at:
            return True
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        expires = self.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        return now > expires
    
    def is_accessible(self) -> bool:
        return bool(self.is_active and not self.is_expired())
