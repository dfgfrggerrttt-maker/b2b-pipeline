"""Market Intelligence schemas"""

from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime


class MarketInsightResponse(BaseModel):
    id: int
    insight_type: str
    segment_type: str
    segment_value: str
    period_start: datetime
    period_end: datetime
    total_count: int
    success_count: int
    conversion_rate: float
    average_value: float
    total_revenue: float
    rank: Optional[int] = None
    metrics_data: Dict[str, Any] = {}
    created_at: datetime
    
    class Config:
        from_attributes = True


class BestPerformingSegment(BaseModel):
    segment_type: str
    segment_value: str
    metric_name: str
    metric_value: float
    rank: int


class MarketIntelligenceSummary(BaseModel):
    best_countries: List[BestPerformingSegment]
    best_industries: List[BestPerformingSegment]
    best_services: List[BestPerformingSegment]
    best_channels: List[BestPerformingSegment]
    most_common_problems: List[Dict[str, Any]]
    best_prices: List[Dict[str, Any]]
    best_messages: List[Dict[str, Any]]
    generated_at: datetime
