"""Setting model"""

from sqlalchemy import Column, Integer, String, Boolean, Text, JSON
from app.database.base import Base, TimestampMixin, AuditMixin


class Setting(Base, TimestampMixin, AuditMixin):
    __tablename__ = "settings"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(Text)
    value_type = Column(String(50), default="string")
    description = Column(String(500))
    category = Column(String(50), default="general")
    is_public = Column(Boolean, default=False)
    is_editable = Column(Boolean, default=True)
