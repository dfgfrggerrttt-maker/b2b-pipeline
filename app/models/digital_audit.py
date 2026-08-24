"""Digital Audit model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base, TimestampMixin


class DigitalAudit(Base, TimestampMixin):
    __tablename__ = "digital_audits"
    
    __table_args__ = (
        Index('idx_audit_company', 'company_id'),
        Index('idx_audit_status', 'status'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(String(50), unique=True, nullable=False, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    intelligence_id = Column(Integer, ForeignKey("company_intelligence.id", ondelete="SET NULL"), nullable=True)
    
    status = Column(String(20), default="pending", nullable=False)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    overall_score = Column(Integer, default=0)
    website_score = Column(Integer, default=0)
    seo_score = Column(Integer, default=0)
    social_score = Column(Integer, default=0)
    contact_score = Column(Integer, default=0)
    
    total_findings = Column(Integer, default=0)
    critical_findings = Column(Integer, default=0)
    major_findings = Column(Integer, default=0)
    minor_findings = Column(Integer, default=0)
    info_findings = Column(Integer, default=0)
    
    provider_used = Column(String(100))
    audit_metadata = Column(JSON)
    error_message = Column(Text)
    
    company = relationship("Company", back_populates="audits")
    intelligence = relationship("CompanyIntelligence", back_populates="audits")
    findings = relationship("AuditFinding", back_populates="audit", cascade="all, delete-orphan")
    opportunities = relationship("Opportunity", back_populates="audit")
    leads = relationship("Lead", back_populates="audit")


class AuditFinding(Base, TimestampMixin):
    __tablename__ = "audit_findings"
    
    __table_args__ = (
        Index('idx_finding_audit', 'audit_id'),
        Index('idx_finding_severity', 'severity'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(String(50), unique=True, nullable=False, index=True)
    audit_id = Column(Integer, ForeignKey("digital_audits.id", ondelete="CASCADE"), nullable=False, index=True)
    
    category = Column(String(50), nullable=False)
    finding = Column(String(255), nullable=False)
    description = Column(Text)
    evidence = Column(Text)
    evidence_url = Column(String(500))
    
    severity = Column(String(20), nullable=False)
    confidence = Column(String(20), nullable=False)
    
    business_impact = Column(Text)
    estimated_impact_value = Column(Float)
    
    suggested_solution = Column(Text)
    recommended_service_code = Column(String(50))
    implementation_complexity = Column(String(20))
    estimated_implementation_days = Column(Integer)
    
    finding_metadata = Column(JSON)
    
    audit = relationship("DigitalAudit", back_populates="findings")
    opportunities = relationship("Opportunity", back_populates="finding")
