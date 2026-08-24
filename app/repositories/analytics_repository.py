"""Analytics repository"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timezone, timedelta

from app.models.analytics_event import AnalyticsEvent
from app.models.lead import Lead
from app.models.demo import Demo
from app.models.proposal import Proposal
from app.models.company import Company
from app.models.invoice import Invoice
from app.core.constants import AnalyticsEventType


class AnalyticsRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create_event(self, event: AnalyticsEvent) -> AnalyticsEvent:
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event
    
    def track_event(
        self, event_type: str, entity_type: Optional[str] = None,
        entity_id: Optional[str] = None, company_id: Optional[int] = None,
        lead_id: Optional[int] = None, user_id: Optional[int] = None,
        country_code: Optional[str] = None, industry_code: Optional[str] = None,
        service_code: Optional[str] = None, score_category: Optional[str] = None,
        channel: Optional[str] = None, monetary_value: Optional[float] = None,
        numeric_value: Optional[float] = None, event_data: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None, user_agent: Optional[str] = None
    ) -> AnalyticsEvent:
        event = AnalyticsEvent(
            event_type=event_type, entity_type=entity_type, entity_id=entity_id,
            company_id=company_id, lead_id=lead_id, user_id=user_id,
            country_code=country_code, industry_code=industry_code,
            service_code=service_code, score_category=score_category,
            channel=channel, monetary_value=monetary_value,
            numeric_value=numeric_value, event_data=event_data or {},
            ip_address=ip_address, user_agent=user_agent
        )
        return self.create_event(event)
    
    def get_events(
        self, event_type: Optional[str] = None, entity_type: Optional[str] = None,
        start_date: Optional[datetime] = None, end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[AnalyticsEvent]:
        query = self.db.query(AnalyticsEvent)
        if event_type:
            query = query.filter(AnalyticsEvent.event_type == event_type)
        if entity_type:
            query = query.filter(AnalyticsEvent.entity_type == entity_type)
        if start_date:
            query = query.filter(AnalyticsEvent.created_at >= start_date)
        if end_date:
            query = query.filter(AnalyticsEvent.created_at <= end_date)
        return query.order_by(desc(AnalyticsEvent.created_at)).limit(limit).all()
    
    def count_events(
        self, event_type: Optional[str] = None,
        start_date: Optional[datetime] = None, end_date: Optional[datetime] = None
    ) -> int:
        query = self.db.query(func.count(AnalyticsEvent.id))
        if event_type:
            query = query.filter(AnalyticsEvent.event_type == event_type)
        if start_date:
            query = query.filter(AnalyticsEvent.created_at >= start_date)
        if end_date:
            query = query.filter(AnalyticsEvent.created_at <= end_date)
        return query.scalar() or 0
    
    def get_conversion_funnel(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        funnel_stages = [
            (AnalyticsEventType.LEAD_CREATED, "leads_created"),
            (AnalyticsEventType.DEMO_CREATED, "demos_created"),
            (AnalyticsEventType.DEMO_VIEWED, "demos_viewed"),
            (AnalyticsEventType.MESSAGE_SENT, "messages_sent"),
            (AnalyticsEventType.MESSAGE_REPLIED, "messages_replied"),
            (AnalyticsEventType.PROPOSAL_CREATED, "proposals_created"),
            (AnalyticsEventType.PROPOSAL_VIEWED, "proposals_viewed"),
            (AnalyticsEventType.LEAD_WON, "deals_won"),
        ]
        funnel = []
        previous_count = None
        for event_type, stage_name in funnel_stages:
            count = self.db.query(func.count(AnalyticsEvent.id)).filter(
                AnalyticsEvent.event_type == event_type,
                AnalyticsEvent.created_at >= start_date,
                AnalyticsEvent.created_at <= end_date
            ).scalar() or 0
            conversion_rate = None
            if previous_count and previous_count > 0:
                conversion_rate = round((count / previous_count) * 100, 2)
            funnel.append({"stage": stage_name, "count": count, "conversion_rate": conversion_rate})
            previous_count = count
        return funnel
    
    def get_revenue_by_segment(
        self, segment_field: str, start_date: datetime, end_date: datetime
    ) -> List[Dict[str, Any]]:
        field_mapping = {
            "country_code": AnalyticsEvent.country_code,
            "industry_code": AnalyticsEvent.industry_code,
            "service_code": AnalyticsEvent.service_code
        }
        if segment_field not in field_mapping:
            return []
        segment_column = field_mapping[segment_field]
        results = self.db.query(
            segment_column,
            func.sum(AnalyticsEvent.monetary_value).label('total_revenue'),
            func.count(AnalyticsEvent.id).label('count')
        ).filter(
            AnalyticsEvent.event_type == AnalyticsEventType.INVOICE_PAID,
            AnalyticsEvent.created_at >= start_date,
            AnalyticsEvent.created_at <= end_date,
            segment_column.isnot(None)
        ).group_by(segment_column).order_by(desc('total_revenue')).all()
        
        total_revenue = sum(r[1] or 0 for r in results)
        return [
            {
                "segment": r[0] or "Unknown",
                "revenue": round(r[1] or 0, 2),
                "count": r[2] or 0,
                "percentage": round(((r[1] or 0) / total_revenue * 100), 2) if total_revenue > 0 else 0
            }
            for r in results
        ]
    
    def get_dashboard_kpis(self, start_date: Optional[datetime] = None) -> Dict[str, Any]:
        total_leads = self.db.query(func.count(Lead.id)).filter(Lead.is_deleted == False).scalar() or 0
        hot_leads = self.db.query(func.count(Lead.id)).filter(
            Lead.is_deleted == False, Lead.score_category == "HOT"
        ).scalar() or 0
        warm_leads = self.db.query(func.count(Lead.id)).filter(
            Lead.is_deleted == False, Lead.score_category == "WARM"
        ).scalar() or 0
        qualified_leads = self.db.query(func.count(Lead.id)).filter(
            Lead.is_deleted == False,
            Lead.status.in_(["qualified", "contacted", "replied", "interested", "demo_viewed", "meeting", "proposal", "negotiation"])
        ).scalar() or 0
        contacted_leads = self.db.query(func.count(Lead.id)).filter(
            Lead.is_deleted == False,
            Lead.status.in_(["contacted", "replied", "interested", "demo_viewed", "meeting", "proposal", "negotiation"])
        ).scalar() or 0
        replied_leads = self.db.query(func.count(Lead.id)).filter(
            Lead.is_deleted == False,
            Lead.status.in_(["replied", "interested", "demo_viewed", "meeting", "proposal", "negotiation"])
        ).scalar() or 0
        demo_views = self.db.query(func.sum(Demo.view_count)).scalar() or 0
        meetings = self.db.query(func.count(Lead.id)).filter(
            Lead.is_deleted == False, Lead.status.in_(["meeting", "proposal", "negotiation"])
        ).scalar() or 0
        proposals = self.db.query(func.count(Proposal.id)).filter(Proposal.is_deleted == False).scalar() or 0
        won_deals = self.db.query(func.count(Lead.id)).filter(
            Lead.is_deleted == False, Lead.status == "won"
        ).scalar() or 0
        lost_deals = self.db.query(func.count(Lead.id)).filter(
            Lead.is_deleted == False, Lead.status == "lost"
        ).scalar() or 0
        total_revenue = self.db.query(func.sum(Invoice.total_amount)).filter(
            Invoice.status == "paid"
        ).scalar() or 0
        closed_deals = won_deals + lost_deals
        conversion_rate = (won_deals / closed_deals * 100) if closed_deals > 0 else 0
        avg_deal_value = (total_revenue / won_deals) if won_deals > 0 else 0
        total_companies = self.db.query(func.count(Company.id)).filter(
            Company.is_deleted == False
        ).scalar() or 0
        
        return {
            "total_companies": total_companies,
            "total_leads": total_leads,
            "hot_leads": hot_leads,
            "warm_leads": warm_leads,
            "qualified_leads": qualified_leads,
            "contacted_leads": contacted_leads,
            "replied_leads": replied_leads,
            "demo_views": demo_views,
            "meetings": meetings,
            "proposals": proposals,
            "won_deals": won_deals,
            "lost_deals": lost_deals,
            "total_revenue": round(total_revenue, 2),
            "conversion_rate": round(conversion_rate, 2),
            "average_deal_value": round(avg_deal_value, 2)
        }
