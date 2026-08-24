"""Lead model"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin, SoftDeleteMixin, AuditMixin


class Lead(Base, TimestampMixin, SoftDeleteMixin, AuditMixin):
    __tablename__ = "leads"
    
    __table_args__ = (
        Index('idx_lead_company', 'company_id'),
        Index('idx_lead_status', 'status'),
        Index('idx_lead_score', 'total_score'),
        Index('idx_lead_category', 'score_category'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(String(50), unique=True, nullable=False, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    opportunity_id = Column(Integer, ForeignKey("opportunities.id", ondelete="SET NULL"), nullable=True)
    audit_id = Column(Integer, ForeignKey("digital_audits.id", ondelete="SET NULL"), nullable=True)
    
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    status = Column(String(30), default="new", nullable=False, index=True)
    score_category = Column(String(20), index=True)
    total_score = Column(Integer, default=0, index=True)
    
    matched_service_id = Column(Integer, ForeignKey("services.id", ondelete="SET NULL"), nullable=True)
    matched_service_code = Column(String(50))
    matched_service_name = Column(String(255))
    
    estimated_price = Column(Float)
    recommended_price = Column(Float)
    minimum_price = Column(Float)
    monthly_price = Column(Float)
    
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    last_contacted_at = Column(DateTime(timezone=True))
    last_replied_at = Column(DateTime(timezone=True))
    next_followup_at = Column(DateTime(timezone=True))
    converted_at = Column(DateTime(timezone=True))
    lost_at = Column(DateTime(timezone=True))
    
    notes = Column(Text)
    lost_reason = Column(String(255))
    lead_metadata = Column(JSON)
    
    company = relationship("Company", back_populates="leads")
    opportunity = relationship("Opportunity", back_populates="leads")
    audit = relationship("DigitalAudit", back_populates="leads")
    matched_service = relationship("Service", back_populates="leads")
    owner = relationship("User", back_populates="owned_leads")
    scores = relationship("LeadScore", back_populates="lead", cascade="all, delete-orphan")
    service_matches = relationship("ServiceMatch", back_populates="lead", cascade="all, delete-orphan")
    proposals = relationship("Proposal", back_populates="lead")
    client = relationship("Client", back_populates="lead", uselist=False)
    messages = relationship("Message", back_populates="lead")
    followups = relationship("Followup", back_populates="lead")
    demos = relationship("Demo", back_populates="lead")
