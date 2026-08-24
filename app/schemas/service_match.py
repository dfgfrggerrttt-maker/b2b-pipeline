"""Service Match schemas"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class ServiceMatchResponse(BaseModel):
    id: int
    lead_id: int
    service_id: int
    rank: int
    match_score: float
    is_recommended: bool
    match_reasons: Optional[Dict[str, Any]] = None
    estimated_price: Optional[float] = None
    recommended_price: Optional[float] = None
    estimated_roi: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ServiceMatchResult(BaseModel):
    lead_id: int
    total_matches: int
    top_matches: List[ServiceMatchResponse]
    recommended_service: Optional[ServiceMatchResponse] = None
