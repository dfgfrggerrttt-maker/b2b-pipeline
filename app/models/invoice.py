"""Invoice model"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Invoice(Base, TimestampMixin):
    __tablename__ = "invoices"
    
    __table_args__ = (
        Index('idx_inv_number', 'invoice_number'),
        Index('idx_inv_client', 'client_id'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String(50), unique=True, nullable=False, index=True)
    
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="SET NULL"), nullable=True)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True)
    
    invoice_type = Column(String(30), nullable=False)
    description = Column(Text)
    
    subtotal = Column(Float, nullable=False)
    tax_amount = Column(Float, default=0)
    discount_amount = Column(Float, default=0)
    total_amount = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")
    
    issue_date = Column(DateTime(timezone=True), nullable=False)
    due_date = Column(DateTime(timezone=True), nullable=False)
    paid_at = Column(DateTime(timezone=True))
    
    status = Column(String(30), default="draft", nullable=False)
    
    payment_method = Column(String(50))
    payment_provider = Column(String(50))
    payment_reference = Column(String(255))
    
    pdf_url = Column(String(500))
    pdf_generated_at = Column(DateTime(timezone=True))
    
    notes = Column(Text)
    invoice_metadata = Column(JSON)
    
    client = relationship("Client", back_populates="invoices")
    subscription = relationship("Subscription", back_populates="invoices")
    
    def is_overdue(self) -> bool:
        if self.status in ["paid", "cancelled", "refunded"]:
            return False
        if not self.due_date:
            return False
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        due = self.due_date
        if due.tzinfo is None:
            due = due.replace(tzinfo=timezone.utc)
        return now > due
