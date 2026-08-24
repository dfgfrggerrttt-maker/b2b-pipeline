"""ROI schemas"""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class ROICalculationRequest(BaseModel):
    lead_id: int
    service_code: Optional[str] = None
    custom_parameters: Optional[Dict[str, Any]] = None


class ROICalculationResponse(BaseModel):
    id: int
    lead_id: int
    service_code: str
    input_parameters: Dict[str, Any]
    current_monthly_cost: float
    estimated_monthly_cost: float
    estimated_monthly_saving: float
    current_monthly_revenue: float
    estimated_monthly_revenue: float
    estimated_monthly_revenue_increase: float
    implementation_cost: float
    monthly_service_cost: float
    total_first_year_cost: float
    total_first_year_benefit: float
    roi_percentage: float
    payback_months: float
    calculation_breakdown: Dict[str, Any]
    disclaimer: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ROISummary(BaseModel):
    lead_id: int
    service_code: str
    service_name: str
    estimated_monthly_saving: float
    estimated_monthly_revenue_increase: float
    total_monthly_benefit: float
    implementation_cost: float
    monthly_service_cost: float
    roi_percentage: float
    payback_months: float
    disclaimer: str
