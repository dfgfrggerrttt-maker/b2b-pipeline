"""Learning schemas"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class LearningRecommendationResponse(BaseModel):
    id: int
    category: str
    title: str
    description: Optional[str] = None
    current_value: Optional[str] = None
    recommended_value: Optional[str] = None
    estimated_impact: Optional[float] = None
    confidence_score: Optional[float] = None
    priority: int
    supporting_data: Dict[str, Any] = {}
    status: str
    approved_by_id: Optional[int] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class RecommendationApproval(BaseModel):
    approved: bool
    rejection_reason: Optional[str] = None
    implementation_notes: Optional[str] = None


class LearningSummary(BaseModel):
    total_recommendations: int
    pending_recommendations: int
    approved_recommendations: int
    implemented_recommendations: int
    top_categories: List[Dict[str, Any]]
    average_confidence: float
    recent_recommendations: List[LearningRecommendationResponse]
