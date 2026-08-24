"""Market Intelligence repository"""

from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime

from app.models.market_insight import MarketInsight


class MarketIntelligenceRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create_insight(self, insight: MarketInsight) -> MarketInsight:
        self.db.add(insight)
        self.db.commit()
        self.db.refresh(insight)
        return insight
    
    def get_latest_insights(
        self, insight_type: Optional[str] = None,
        segment_type: Optional[str] = None, limit: int = 50
    ) -> List[MarketInsight]:
        query = self.db.query(MarketInsight)
        if insight_type:
            query = query.filter(MarketInsight.insight_type == insight_type)
        if segment_type:
            query = query.filter(MarketInsight.segment_type == segment_type)
        return query.order_by(desc(MarketInsight.created_at)).limit(limit).all()
    
    def get_top_performers(
        self, insight_type: str, period_start: datetime,
        period_end: datetime, limit: int = 10
    ) -> List[MarketInsight]:
        return self.db.query(MarketInsight).filter(
            MarketInsight.insight_type == insight_type,
            MarketInsight.period_start >= period_start,
            MarketInsight.period_end <= period_end
        ).order_by(desc(MarketInsight.conversion_rate)).limit(limit).all()
