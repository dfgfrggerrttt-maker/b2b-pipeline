"""Consent model"""

from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class ConsentRecord(Base, TimestampMixin):
    __tablename__ = "consent_records"
    
    __table_args__ = (Index('idx_consent_company', 'company_id'),)
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    contact_value = Column(String(255), nullable=False)
    contact_type = Column(String(20), nullable=False)
    channel = Column(String(20), nullable=False)
    
    consent_type = Column(String(50), nullable=False)
    consent_given = Column(Boolean, default=True, nullable=False)
    consent_date = Column(DateTime(timezone=True), nullable=False)
    
    legal_basis_description = Column(Text)
    evidence_url = Column(String(500))
    evidence_notes = Column(Text)
    
    withdrawn = Column(Boolean, default=False)
    withdrawn_at = Column(DateTime(timezone=True))
    withdrawal_reason = Column(Text)
    
    consent_metadata = Column(JSON)
    
    company = relationship("Company", back_populates="consent_records")
    
    def is_valid(self) -> bool:
        return self.consent_given and not self.withdrawn
