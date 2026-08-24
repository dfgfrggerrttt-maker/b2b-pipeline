"""Lead Score schemas"""

from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime


class LeadScoreResponse(BaseModel):
    id: int
    lead_id: int
    total_score: int
    score_category: str
    problem_severity_score: int
    company_size_score: int
    industry_score: int
    country_score: int
    digital_readiness_score: int
    estimated_budget_score: int
    roi_score: int
    data_quality_score: int
    service_fit_score: int
    buying_signals_score: int
    previous_interaction_score: int
    weights_used: Optional[Dict[str, float]] = None
    scoring_version: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ScoringBreakdown(BaseModel):
    lead_id: int
    total_score: int
    score_category: str
    factors: Dict[str, Dict[str, Any]]
    weights_used: Dict[str, float]
    recommendations: List[str]
