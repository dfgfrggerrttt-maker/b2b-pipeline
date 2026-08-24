"""Client model"""

from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin, SoftDeleteMixin


class Client(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "clients"
    
    __table_args__ = (
        Index('idx_client_token', 'client_token'),
        Index('idx_client_company', 'company_id'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    client_token = Column(String(64), unique=True, nullable=False, index=True)
    client_number = Column(String(50), unique=True, nullable=False, index=True)
    
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="SET NULL"), nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    client_name = Column(String(255), nullable=False)
    contact_name = Column(String(255))
    contact_email = Column(String(255))
    contact_phone = Column(String(50))
    
    portal_enabled = Column(Boolean, default=True)
    portal_password_hash = Column(String(255))
    portal_last_login = Column(DateTime(timezone=True))
    
    status = Column(String(30), default="active", nullable=False)
    
    contract_start = Column(DateTime(timezone=True))
    contract_end = Column(DateTime(timezone=True))
    contract_value = Column(Float)
    
    notes = Column(Text)
    client_metadata = Column(JSON)
    
    lead = relationship("Lead", back_populates="client")
    company = relationship("Company", back_populates="clients")
    owner = relationship("User", back_populates="managed_clients")
    proposals = relationship("Proposal", back_populates="client")
    subscriptions = relationship("Subscription", back_populates="client")
    invoices = relationship("Invoice", back_populates="client")
    deliverables = relationship("Deliverable", back_populates="client")
    messages = relationship("ClientMessage", back_populates="client")
    consent_records = relationship("ConsentRecord", back_populates="company")
