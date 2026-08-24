"""Industry model"""

from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Industry(Base, TimestampMixin):
    __tablename__ = "industries"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name_en = Column(String(100), nullable=False)
    name_ar = Column(String(100), nullable=False)
    description = Column(Text)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    priority = Column(Integer, default=0)
    
    country = relationship("Country", back_populates="industries")
    companies = relationship("Company", back_populates="industry")
