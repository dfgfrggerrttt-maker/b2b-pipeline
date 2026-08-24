"""ROI Calculation model"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, Index, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class ROICalculation(Base, TimestampMixin):
    __tablename__ = "roi_calculations"
    
    __table_args__ = (Index('idx_roi_lead', 'lead_id'),)
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    service_code = Column(String(50), index=True)
    
    input_parameters = Column(JSON)
    
    current_monthly_cost = Column(Float)
    estimated_monthly_cost = Column(Float)
    estimated_monthly_saving = Column(Float)
    
    current_monthly_revenue = Column(Float)
    estimated_monthly_revenue = Column(Float)
    estimated_monthly_revenue_increase = Column(Float)
    
    implementation_cost = Column(Float)
    monthly_service_cost = Column(Float)
    total_first_year_cost = Column(Float)
    total_first_year_benefit = Column(Float)
    
    roi_percentage = Column(Float)
    payback_months = Column(Float)
    
    calculation_breakdown = Column(JSON)
    disclaimer = Column(Text)
    calculation_version = Column(String(20), default="1.0")
    
    lead = relationship("Lead", backref="roi_calculations")
