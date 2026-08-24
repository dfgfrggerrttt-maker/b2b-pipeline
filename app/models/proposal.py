"""Proposal model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin, SoftDeleteMixin


class Proposal(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "proposals"
    
    __table_args__ = (
        Index('idx_prop_token', 'proposal_token'),
        Index('idx_prop_lead', 'lead_id'),
        Index('idx_prop_status', 'status'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    proposal_token = Column(String(64), unique=True, nullable=False, index=True)
    proposal_number = Column(String(50), unique=True, nullable=False, index=True)
    
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="SET NULL"), nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="SET NULL"), nullable=True)
    service_id = Column(Integer, ForeignKey("services.id", ondelete="SET NULL"), nullable=True)
    
    title = Column(String(255), nullable=False)
    executive_summary = Column(Text)
    problem_statement = Column(Text)
    evidence_section = Column(Text)
    solution_section = Column(Text)
    features_section = Column(JSON, default=list)
    benefits_section = Column(JSON, default=list)
    implementation_plan = Column(JSON, default=list)
    timeline_section = Column(Text)
    terms_section = Column(Text)
    
    setup_price = Column(Float)
    monthly_price = Column(Float)
    currency = Column(String(3), default="USD")
    discount_applied = Column(Float, default=0)
    valid_until = Column(DateTime(timezone=True))
    
    contact_name = Column(String(255))
    contact_email = Column(String(255))
    contact_phone = Column(String(50))
    
    pdf_url = Column(String(500))
    pdf_generated_at = Column(DateTime(timezone=True))
    pdf_provider = Column(String(50))
    
    status = Column(String(30), default="draft", nullable=False)
    view_count = Column(Integer, default=0)
    last_viewed_at = Column(DateTime(timezone=True))
    sent_at = Column(DateTime(timezone=True))
    accepted_at = Column(DateTime(timezone=True))
    rejected_at = Column(DateTime(timezone=True))
    
    created_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    proposal_metadata = Column(JSON)
    
    lead = relationship("Lead", back_populates="proposals")
    company = relationship("Company", back_populates="proposals")
    client = relationship("Client", back_populates="proposals")
    service = relationship("Service", back_populates="proposals")
    created_by = relationship("User", back_populates="created_proposals")
    
    def is_expired(self) -> bool:
        if not self.valid_until:
            return False
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        valid_until = self.valid_until
        if valid_until.tzinfo is None:
            valid_until = valid_until.replace(tzinfo=timezone.utc)
        return now > valid_until
