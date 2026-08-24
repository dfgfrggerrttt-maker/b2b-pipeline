"""Message Template model"""

from sqlalchemy import Column, Integer, String, Boolean, Text, Index, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin, SoftDeleteMixin


class MessageTemplate(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "message_templates"
    
    __table_args__ = (
        Index('idx_mtemplate_code', 'code'),
        Index('idx_mtemplate_channel', 'channel'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    channel = Column(String(20), nullable=False)
    stage = Column(String(30), nullable=False)
    
    subject = Column(String(255))
    body = Column(Text, nullable=False)
    
    placeholders = Column(JSON, default=list)
    target_industries = Column(JSON, default=list)
    target_score_categories = Column(JSON, default=list)
    
    is_active = Column(Boolean, default=True, nullable=False)
    is_system = Column(Boolean, default=False)
    priority = Column(Integer, default=0)
    
    usage_count = Column(Integer, default=0)
    success_rate = Column(Integer, default=0)
    
    template_metadata = Column(JSON)
    
    messages = relationship("Message", back_populates="template")
