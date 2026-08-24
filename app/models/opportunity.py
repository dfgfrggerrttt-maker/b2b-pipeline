"""Opportunity model"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Opportunity(Base, TimestampMixin):
    __tablename__ = "opportunities"
    
    __table_args__ = (
        Index('idx_opp_company', 'company_id'),
        Index('idx_opp_priority', 'priority'),
        Index('idx_opp_status', 'status'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    opportunity_id = Column(String(50), unique=True, nullable=False, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    audit_id = Column(Integer, ForeignKey("digital_audits.id", ondelete="SET NULL"), nullable=True, index=True)
    finding_id = Column(Integer, ForeignKey("audit_findings.id", ondelete="SET NULL"), nullable=True, index=True)
    
    title = Column(String(255), nullable=False)
    problem = Column(Text, nullable=False)
    evidence = Column(Text)
    
    severity = Column(String(20), nullable=False)
    confidence = Column(String(20), nullable=False)
    business_impact = Column(Text)
    priority = Column(Integer, default=0)
    
    recommended_service_code = Column(String(50))
    recommended_service_name = Column(String(255))
    solution_description = Column(Text)
    
    estimated_roi_percentage = Column(Float)
    estimated_monthly_saving = Column(Float)
    estimated_monthly_revenue_increase = Column(Float)
    estimated_implementation_days = Column(Integer)
    estimated_implementation_cost = Column(Float)
    
    status = Column(String(20), default="detected")
    notes = Column(Text)
    
    opportunity_metadata = Column(JSON)
    
    company = relationship("Company", back_populates="opportunities")
    audit = relationship("DigitalAudit", back_populates="opportunities")
    finding = relationship("AuditFinding", back_populates="opportunities")
    leads = relationship("Lead", back_populates="opportunity")
