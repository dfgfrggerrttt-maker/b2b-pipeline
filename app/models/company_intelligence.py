"""Company Intelligence model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class CompanyIntelligence(Base, TimestampMixin):
    __tablename__ = "company_intelligence"
    
    __table_args__ = (
        Index('idx_ci_company', 'company_id'),
        Index('idx_ci_digital_score', 'digital_score'),
        Index('idx_ci_opportunity_score', 'opportunity_score'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    
    has_website = Column(Boolean, default=False)
    has_whatsapp = Column(Boolean, default=False)
    has_booking = Column(Boolean, default=False)
    has_contact_form = Column(Boolean, default=False)
    has_pricing = Column(Boolean, default=False)
    has_services_page = Column(Boolean, default=False)
    has_facebook = Column(Boolean, default=False)
    has_instagram = Column(Boolean, default=False)
    has_twitter = Column(Boolean, default=False)
    has_linkedin = Column(Boolean, default=False)
    has_tiktok = Column(Boolean, default=False)
    has_google_business = Column(Boolean, default=False)
    google_rating = Column(Float)
    google_review_count = Column(Integer, default=0)
    
    digital_score = Column(Integer, default=0)
    opportunity_score = Column(Integer, default=0)
    
    snapshot_data = Column(JSON)
    last_analyzed_at = Column(DateTime(timezone=True))
    analysis_version = Column(String(20), default="1.0")
    
    company = relationship("Company", back_populates="intelligence_snapshots")
    audits = relationship("DigitalAudit", back_populates="intelligence", cascade="all, delete-orphan")
