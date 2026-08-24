"""Analytics service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta

from app.models.analytics_event import AnalyticsEvent
from app.repositories.analytics_repository import AnalyticsRepository
from app.core.constants import AnalyticsEventType
from app.core.logging import get_logger

logger = get_logger(__name__)


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db
        self.analytics_repo = AnalyticsRepository(db)
    
    def track_event(self, event_type: str, **kwargs) -> AnalyticsEvent:
        return self.analytics_repo.track_event(event_type=event_type, **kwargs)
    
    def get_dashboard_kpis(self, days: int = 30) -> Dict[str, Any]:
        start_date = datetime.now(timezone.utc) - timedelta(days=days)
        return self.analytics_repo.get_dashboard_kpis(start_date)
    
    def get_conversion_funnel(self, days: int = 30) -> List[Dict[str, Any]]:
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        return self.analytics_repo.get_conversion_funnel(start_date, end_date)
    
    def get_revenue_by_country(self, days: int = 30) -> List[Dict[str, Any]]:
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        return self.analytics_repo.get_revenue_by_segment("country_code", start_date, end_date)
    
    def get_revenue_by_service(self, days: int = 30) -> List[Dict[str, Any]]:
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        return self.analytics_repo.get_revenue_by_segment("service_code", start_date, end_date)
    
    def get_revenue_by_industry(self, days: int = 30) -> List[Dict[str, Any]]:
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        return self.analytics_repo.get_revenue_by_segment("industry_code", start_date, end_date)
    
    def get_performance_metrics(self, days: int = 30) -> List[Dict[str, Any]]:
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        previous_start = start_date - timedelta(days=days)
        
        metrics = []
        event_types = [
            (AnalyticsEventType.LEAD_CREATED, "Leads Created"),
            (AnalyticsEventType.DEMO_VIEWED, "Demo Views"),
            (AnalyticsEventType.PROPOSAL_CREATED, "Proposals Created"),
            (AnalyticsEventType.LEAD_WON, "Deals Won"),
            (AnalyticsEventType.MESSAGE_REPLIED, "Message Replies"),
        ]
        
        for event_type, name in event_types:
            current = self.analytics_repo.count_events(event_type, start_date, end_date)
            previous = self.analytics_repo.count_events(event_type, previous_start, start_date)
            
            change = None
            if previous > 0:
                change = round(((current - previous) / previous) * 100, 2)
            
            trend = "stable"
            if previous == 0:
                trend = "up" if current > 0 else "stable"
            elif current > previous:
                trend = "up"
            elif current < previous:
                trend = "down"
            
            metrics.append({"name": name, "value": current, "change": change, "trend": trend})
        
        return metrics
    
    def get_recent_activity(self, limit: int = 20) -> List[Dict[str, Any]]:
        events = self.analytics_repo.get_events(limit=limit)
        return [
            {
                "id": event.id,
                "event_type": event.event_type,
                "entity_type": event.entity_type,
                "entity_id": event.entity_id,
                "created_at": event.created_at.isoformat() if event.created_at else None,
                "event_data": event.event_data
            }
            for event in events
        ]
    
    def get_complete_dashboard(self, days: int = 30) -> Dict[str, Any]:
        return {
            "kpis": self.get_dashboard_kpis(days),
            "conversion_funnel": self.get_conversion_funnel(days),
            "revenue_by_country": self.get_revenue_by_country(days),
            "revenue_by_service": self.get_revenue_by_service(days),
            "revenue_by_industry": self.get_revenue_by_industry(days),
            "performance_metrics": self.get_performance_metrics(days),
            "recent_activity": self.get_recent_activity()
        }
