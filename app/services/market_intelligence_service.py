"""Market Intelligence service"""

from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Integer
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta

from app.models.market_insight import MarketInsight
from app.models.lead import Lead
from app.models.company import Company
from app.models.country import Country
from app.models.industry import Industry
from app.models.service import Service
from app.models.message import Message
from app.repositories.market_intelligence_repository import MarketIntelligenceRepository
from app.core.constants import InsightType, MessageStatus
from app.core.logging import get_logger

logger = get_logger(__name__)


class MarketIntelligenceService:
    def __init__(self, db: Session):
        self.db = db
        self.mi_repo = MarketIntelligenceRepository(db)
    
    def generate_insights(self, days: int = 30) -> List[MarketInsight]:
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        
        insights = []
        errors = []
        
        generators = [
            ("country", self._generate_country_insights),
            ("industry", self._generate_industry_insights),
            ("service", self._generate_service_insights),
            ("channel", self._generate_channel_insights),
        ]
        
        for name, generator in generators:
            try:
                result = generator(start_date, end_date)
                insights.extend(result)
            except Exception as e:
                logger.error(f"Failed to generate {name} insights: {str(e)}")
                errors.append({"type": name, "error": str(e)})
        
        logger.info(f"Generated {len(insights)} market insights, {len(errors)} errors")
        return insights
    
    def _generate_country_insights(self, start_date, end_date) -> List[MarketInsight]:
        insights = []
        results = self.db.query(
            Country.code,
            func.count(Lead.id).label('total_leads'),
            func.sum(cast(Lead.status == 'won', Integer)).label('won_leads')
        ).join(Company, Lead.company_id == Company.id
        ).join(Country, Company.country_id == Country.id
        ).filter(
            Lead.created_at >= start_date, Lead.created_at <= end_date,
            Lead.is_deleted == False
        ).group_by(Country.code).all()
        
        for rank, (code, total, won) in enumerate(results, start=1):
            conversion_rate = (won / total * 100) if total > 0 else 0
            insight = MarketInsight(
                insight_type=InsightType.COUNTRY_PERFORMANCE,
                segment_type="country", segment_value=code,
                period_start=start_date, period_end=end_date,
                total_count=total, success_count=won or 0,
                conversion_rate=round(conversion_rate, 2), rank=rank,
                metrics_data={"total_leads": total, "won_leads": won or 0}
            )
            self.db.add(insight)
            insights.append(insight)
        
        self.db.commit()
        return insights
    
    def _generate_industry_insights(self, start_date, end_date) -> List[MarketInsight]:
        insights = []
        results = self.db.query(
            Industry.code,
            func.count(Lead.id).label('total_leads'),
            func.sum(cast(Lead.status == 'won', Integer)).label('won_leads')
        ).join(Company, Lead.company_id == Company.id
        ).join(Industry, Company.industry_id == Industry.id
        ).filter(
            Lead.created_at >= start_date, Lead.created_at <= end_date,
            Lead.is_deleted == False
        ).group_by(Industry.code).all()
        
        for rank, (code, total, won) in enumerate(results, start=1):
            conversion_rate = (won / total * 100) if total > 0 else 0
            insight = MarketInsight(
                insight_type=InsightType.INDUSTRY_PERFORMANCE,
                segment_type="industry", segment_value=code,
                period_start=start_date, period_end=end_date,
                total_count=total, success_count=won or 0,
                conversion_rate=round(conversion_rate, 2), rank=rank
            )
            self.db.add(insight)
            insights.append(insight)
        
        self.db.commit()
        return insights
    
    def _generate_service_insights(self, start_date, end_date) -> List[MarketInsight]:
        insights = []
        results = self.db.query(
            Service.code,
            func.count(Lead.id).label('total_leads'),
            func.sum(cast(Lead.status == 'won', Integer)).label('won_leads'),
            func.avg(Lead.recommended_price).label('avg_price')
        ).join(Service, Lead.matched_service_id == Service.id
        ).filter(
            Lead.created_at >= start_date, Lead.created_at <= end_date,
            Lead.is_deleted == False, Lead.matched_service_id.isnot(None)
        ).group_by(Service.code).all()
        
        for rank, (code, total, won, avg_price) in enumerate(results, start=1):
            conversion_rate = (won / total * 100) if total > 0 else 0
            insight = MarketInsight(
                insight_type=InsightType.SERVICE_PERFORMANCE,
                segment_type="service", segment_value=code,
                period_start=start_date, period_end=end_date,
                total_count=total, success_count=won or 0,
                conversion_rate=round(conversion_rate, 2),
                average_value=round(avg_price or 0, 2), rank=rank
            )
            self.db.add(insight)
            insights.append(insight)
        
        self.db.commit()
        return insights
    
    def _generate_channel_insights(self, start_date, end_date) -> List[MarketInsight]:
        insights = []
        results = self.db.query(
            Message.channel,
            func.count(Message.id).label('total_messages'),
            func.sum(cast(Message.status == MessageStatus.REPLIED, Integer)).label('replied_messages')
        ).filter(
            Message.created_at >= start_date, Message.created_at <= end_date
        ).group_by(Message.channel).all()
        
        for rank, (channel, total, replied) in enumerate(results, start=1):
            reply_rate = (replied / total * 100) if total > 0 else 0
            insight = MarketInsight(
                insight_type=InsightType.CHANNEL_PERFORMANCE,
                segment_type="channel", segment_value=channel,
                period_start=start_date, period_end=end_date,
                total_count=total, success_count=replied or 0,
                conversion_rate=round(reply_rate, 2), rank=rank
            )
            self.db.add(insight)
            insights.append(insight)
        
        self.db.commit()
        return insights
    
    def get_market_intelligence_summary(self, days: int = 30) -> Dict[str, Any]:
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        
        best_countries = self.mi_repo.get_top_performers(InsightType.COUNTRY_PERFORMANCE, start_date, end_date, 5) or []
        best_industries = self.mi_repo.get_top_performers(InsightType.INDUSTRY_PERFORMANCE, start_date, end_date, 5) or []
        best_services = self.mi_repo.get_top_performers(InsightType.SERVICE_PERFORMANCE, start_date, end_date, 5) or []
        best_channels = self.mi_repo.get_top_performers(InsightType.CHANNEL_PERFORMANCE, start_date, end_date, 5) or []
        
        return {
            "best_countries": [
                {"segment_type": "country", "segment_value": i.segment_value, "metric_name": "conversion_rate", "metric_value": i.conversion_rate, "rank": i.rank}
                for i in best_countries
            ],
            "best_industries": [
                {"segment_type": "industry", "segment_value": i.segment_value, "metric_name": "conversion_rate", "metric_value": i.conversion_rate, "rank": i.rank}
                for i in best_industries
            ],
            "best_services": [
                {"segment_type": "service", "segment_value": i.segment_value, "metric_name": "conversion_rate", "metric_value": i.conversion_rate, "rank": i.rank}
                for i in best_services
            ],
            "best_channels": [
                {"segment_type": "channel", "segment_value": i.segment_value, "metric_name": "reply_rate", "metric_value": i.conversion_rate, "rank": i.rank}
                for i in best_channels
            ],
            "most_common_problems": [],
            "best_prices": [],
            "best_messages": [],
            "generated_at": datetime.now(timezone.utc).isoformat()
        }
