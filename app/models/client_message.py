"""Client Message model"""

from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class ClientMessage(Base, TimestampMixin):
    __tablename__ = "client_messages"
    
    __table_args__ = (Index('idx_cmsg_client', 'client_id'),)
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="CASCADE"), nullable=False)
    sent_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    direction = Column(String(20), nullable=False)
    subject = Column(String(255))
    body = Column(Text, nullable=False)
    
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime(timezone=True))
    
    category = Column(String(50), default="general")
    priority = Column(String(20), default="normal")
    message_metadata = Column(JSON)
    
    client = relationship("Client", back_populates="messages")
    sent_by = relationship("User", backref="sent_client_messages")
