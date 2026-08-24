"""Country model"""

from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Country(Base, TimestampMixin):
    __tablename__ = "countries"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(3), unique=True, nullable=False, index=True)
    name_en = Column(String(100), nullable=False)
    name_ar = Column(String(100), nullable=False)
    currency = Column(String(3), nullable=False)
    phone_code = Column(String(10), nullable=False)
    timezone = Column(String(50), nullable=False)
    default_language = Column(String(10), default="ar")
    is_active = Column(Boolean, default=True, nullable=False)
    
    industries = relationship("Industry", back_populates="country")
    companies = relationship("Company", back_populates="country")
