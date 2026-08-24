"""Suppression model"""

from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class SuppressionEntry(Base, TimestampMixin):
    __tablename__ = "suppression_entries"
    
    __table_args__ = (Index('idx_supp_contact', 'contact_value'),)
    
    id = Column(Integer, primary_key=True, index=True)
    contact_value = Column(String(255), nullable=False, index=True)
    contact_type = Column(String(20), nullable=False)
    channel = Column(String(20), nullable=False)
    reason = Column(String(50), nullable=False)
    details = Column(Text)
    
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="SET NULL"), nullable=True)
    added_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    is_permanent = Column(Boolean, default=True)
    expires_at = Column(DateTime(timezone=True))
    suppression_metadata = Column(JSON)
    
    company = relationship("Company", backref="suppression_entries")
    lead = relationship("Lead", backref="suppression_entries")
    added_by = relationship("User", backref="added_suppressions")
    
    def is_active(self) -> bool:
        if self.is_permanent:
            return True
        if self.expires_at:
            from datetime import datetime, timezone
            now = datetime.now(timezone.utc)
            expires = self.expires_at
            if expires.tzinfo is None:
                expires = expires.replace(tzinfo=timezone.utc)
            return now < expires
        return True
