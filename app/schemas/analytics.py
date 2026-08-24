"""Analytics schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.core.constants import AnalyticsEventType


class AnalyticsEventCreate(BaseModel):
    event_type: str
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    company_id: Optional[int] = None
    lead_id: Optional[int] = None
    country_code: Optional[str] = None
    industry_code: Optional[str] = None
    service_code: Optional[str] = None
    score_category: Optional[str] = None
    channel: Optional[str] = None
    monetary_value: Optional[float] = None
    numeric_value: Optional[float] = None
    event_data: Optional[Dict[str, Any]] = {}
    
    @field_validator('event_type')
    @classmethod
    def validate_event_type(cls, v):
        valid_types = [
            AnalyticsEventType.LEAD_CREATED, AnalyticsEventType.LEAD_SCORED,
            AnalyticsEventType.LEAD_WON, AnalyticsEventType.LEAD_LOST,
            AnalyticsEventType.DEMO_CREATED, AnalyticsEventType.DEMO_VIEWED,
            AnalyticsEventType.MESSAGE_SENT, AnalyticsEventType.MESSAGE_REPLIED,
            AnalyticsEventType.PROPOSAL_CREATED, AnalyticsEventType.PROPOSAL_ACCEPTED,
            AnalyticsEventType.CLIENT_CREATED, AnalyticsEventType.INVOICE_PAID,
        ]
        if v not in valid_types:
            raise ValueError(f'Invalid event type: {v}')
        return v


class DashboardKPIs(BaseModel):
    total_companies: int = 0
    total_leads: int = 0
    hot_leads: int = 0
    warm_leads: int = 0
    qualified_leads: int = 0
    contacted_leads: int = 0
    replied_leads: int = 0
    demo_views: int = 0
    meetings: int = 0
    proposals: int = 0
    won_deals: int = 0
    lost_deals: int = 0
    total_revenue: float = 0
    conversion_rate: float = 0
    average_deal_value: float = 0


class ConversionFunnel(BaseModel):
    stage: str
    count: int
    conversion_rate: Optional[float] = None


class RevenueBySegment(BaseModel):
    segment: str
    revenue: float
    count: int
    percentage: float


class PerformanceMetric(BaseModel):
    name: str
    value: float
    change: Optional[float] = None
    trend: Optional[str] = None


class DashboardResponse(BaseModel):
    kpis: DashboardKPIs
    conversion_funnel: List[ConversionFunnel]
    revenue_by_country: List[RevenueBySegment]
    revenue_by_service: List[RevenueBySegment]
    revenue_by_industry: List[RevenueBySegment]
    performance_metrics: List[PerformanceMetric]
    recent_activity: List[Dict[str, Any]]
