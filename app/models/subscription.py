"""Subscription model"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Subscription(Base, TimestampMixin):
    __tablename__ = "subscriptions"
    
    __table_args__ = (Index('idx_sub_client', 'client_id'),)
    
    id = Column(Integer, primary_key=True, index=True)
    subscription_number = Column(String(50), unique=True, nullable=False, index=True)
    
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="CASCADE"), nullable=False)
    service_id = Column(Integer, ForeignKey("services.id", ondelete="SET NULL"), nullable=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="SET NULL"), nullable=True)
    
    subscription_type = Column(String(30), nullable=False)
    monthly_amount = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")
    setup_fee = Column(Float, default=0)
    
    billing_cycle = Column(String(20), default="monthly")
    next_billing_date = Column(DateTime(timezone=True))
    last_billed_at = Column(DateTime(timezone=True))
    
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True))
    
    status = Column(String(30), default="active", nullable=False)
    
    cancelled_at = Column(DateTime(timezone=True))
    cancellation_reason = Column(Text)
    
    subscription_metadata = Column(JSON)
    
    client = relationship("Client", back_populates="subscriptions")
    service = relationship("Service", back_populates="subscriptions")
    deliverables = relationship("Deliverable", back_populates="subscription")
    invoices = relationship("Invoice", back_populates="subscription")
    
    def is_active(self) -> bool:
        if self.status != "active":
            return False
        if self.end_date:
            from datetime import datetime, timezone
            now = datetime.now(timezone.utc)
            end = self.end_date
            if end.tzinfo is None:
                end = end.replace(tzinfo=timezone.utc)
            return now < end
        return True
