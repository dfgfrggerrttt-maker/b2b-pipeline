"""Company model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base, TimestampMixin, SoftDeleteMixin, AuditMixin


class Company(Base, TimestampMixin, SoftDeleteMixin, AuditMixin):
    __tablename__ = "companies"
    
    __table_args__ = (
        Index('idx_companies_name', 'name'),
        Index('idx_companies_country', 'country_id'),
        Index('idx_companies_industry', 'industry_id'),
        Index('idx_companies_city', 'city'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    city = Column(String(100), nullable=False, index=True)
    address = Column(Text)
    industry_id = Column(Integer, ForeignKey("industries.id"), nullable=True, index=True)
    website = Column(String(500), index=True)
    phone = Column(String(50), index=True)
    email = Column(String(255), index=True)
    whatsapp = Column(String(50))
    google_business_url = Column(String(500))
    facebook_url = Column(String(500))
    instagram_url = Column(String(500))
    twitter_url = Column(String(500))
    linkedin_url = Column(String(500))
    tiktok_url = Column(String(500))
    google_place_id = Column(String(100), index=True)
    rating = Column(Float)
    review_count = Column(Integer, default=0)
    description = Column(Text)
    is_verified = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True, nullable=False)
    source = Column(String(100), nullable=False)
    source_id = Column(String(255))
    source_metadata = Column(JSON)
    last_harvested_at = Column(DateTime(timezone=True))
    deduplication_hash = Column(String(64), index=True)
    
    country = relationship("Country", back_populates="companies")
    industry = relationship("Industry", back_populates="companies")
    contacts = relationship("CompanyContact", back_populates="company", cascade="all, delete-orphan")
    sources = relationship("CompanySource", back_populates="company", cascade="all, delete-orphan")
    intelligence_snapshots = relationship("CompanyIntelligence", back_populates="company", cascade="all, delete-orphan")
    audits = relationship("DigitalAudit", back_populates="company", cascade="all, delete-orphan")
    opportunities = relationship("Opportunity", back_populates="company", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="company")
    proposals = relationship("Proposal", back_populates="company")
    clients = relationship("Client", back_populates="company")


class CompanyContact(Base, TimestampMixin):
    __tablename__ = "company_contacts"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    contact_type = Column(String(50), nullable=False)
    value = Column(String(500), nullable=False)
    is_primary = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    source = Column(String(100))
    notes = Column(Text)
    
    company = relationship("Company", back_populates="contacts")


class CompanySource(Base, TimestampMixin):
    __tablename__ = "company_sources"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    source_name = Column(String(100), nullable=False)
    source_id = Column(String(255))
    source_url = Column(String(500))
    raw_data = Column(JSON)
    harvested_at = Column(DateTime(timezone=True), server_default=func.now())
    
    company = relationship("Company", back_populates="sources")
