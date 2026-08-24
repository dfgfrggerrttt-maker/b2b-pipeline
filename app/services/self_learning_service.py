"""Self-Learning service"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta

from app.models.learning_recommendation import LearningRecommendation
from app.repositories.market_intelligence_repository import MarketIntelligenceRepository
from app.core.constants import RecommendationCategory, RecommendationStatus, InsightType
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.logging import get_logger

logger = get_logger(__name__)


class SelfLearningService:
    def __init__(self, db: Session):
        self.db = db
        self.mi_repo = MarketIntelligenceRepository(db)
    
    def generate_recommendations(self, days: int = 30) -> List[LearningRecommendation]:
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        
        recommendations = []
        errors = []
        
        generators = [
            ("targeting", self._generate_targeting_recommendations),
            ("messaging", self._generate_messaging_recommendations),
            ("service_mix", self._generate_service_mix_recommendations),
        ]
        
        for name, generator in generators:
            try:
                result = generator(start_date, end_date)
                recommendations.extend(result)
            except Exception as e:
                logger.error(f"Failed to generate {name} recommendations: {str(e)}")
                errors.append({"type": name, "error": str(e)})
        
        logger.info(f"Generated {len(recommendations)} recommendations")
        return recommendations
    
    def _generate_targeting_recommendations(self, start_date, end_date) -> List[LearningRecommendation]:
        recommendations = []
        
        country_insights = self.mi_repo.get_top_performers(InsightType.COUNTRY_PERFORMANCE, start_date, end_date, 3) or []
        if country_insights:
            top = country_insights[0]
            if top.conversion_rate and top.conversion_rate > 10:
                rec = LearningRecommendation(
                    category=RecommendationCategory.TARGETING,
                    title=f"Increase focus on {top.segment_value} market",
                    description=f"Market analysis shows {top.segment_value} has {top.conversion_rate:.1f}% conversion rate.",
                    current_value="Current distribution",
                    recommended_value=f"Increase allocation to {top.segment_value}",
                    estimated_impact=round(top.conversion_rate, 2),
                    confidence_score=80, priority=8,
                    supporting_data={"country": top.segment_value, "conversion_rate": top.conversion_rate, "total_leads": top.total_count or 0},
                    expires_at=end_date + timedelta(days=30)
                )
                self.db.add(rec)
                recommendations.append(rec)
        
        self.db.commit()
        return recommendations
    
    def _generate_messaging_recommendations(self, start_date, end_date) -> List[LearningRecommendation]:
        recommendations = []
        
        channel_insights = self.mi_repo.get_top_performers(InsightType.CHANNEL_PERFORMANCE, start_date, end_date, 3) or []
        if channel_insights:
            top = channel_insights[0]
            if top.conversion_rate and top.conversion_rate > 15:
                rec = LearningRecommendation(
                    category=RecommendationCategory.MESSAGING,
                    title=f"Increase usage of {top.segment_value} channel",
                    description=f"Analysis shows {top.segment_value} has {top.conversion_rate:.1f}% reply rate.",
                    current_value="Current channel mix",
                    recommended_value=f"Increase {top.segment_value} usage",
                    estimated_impact=round(top.conversion_rate, 2),
                    confidence_score=70, priority=6,
                    supporting_data={"channel": top.segment_value, "reply_rate": top.conversion_rate},
                    expires_at=end_date + timedelta(days=30)
                )
                self.db.add(rec)
                recommendations.append(rec)
        
        self.db.commit()
        return recommendations
    
    def _generate_service_mix_recommendations(self, start_date, end_date) -> List[LearningRecommendation]:
        recommendations = []
        
        service_insights = self.mi_repo.get_top_performers(InsightType.SERVICE_PERFORMANCE, start_date, end_date, 3) or []
        if service_insights:
            top = service_insights[0]
            if top.conversion_rate and top.conversion_rate > 15:
                rec = LearningRecommendation(
                    category=RecommendationCategory.SERVICE_MIX,
                    title=f"Promote {top.segment_value} service",
                    description=f"Analysis shows {top.segment_value} has {top.conversion_rate:.1f}% conversion rate.",
                    current_value="Current service mix",
                    recommended_value=f"Increase {top.segment_value} promotion",
                    estimated_impact=round(top.conversion_rate, 2),
                    confidence_score=75, priority=7,
                    supporting_data={"service": top.segment_value, "conversion_rate": top.conversion_rate, "avg_price": top.average_value or 0},
                    expires_at=end_date + timedelta(days=30)
                )
                self.db.add(rec)
                recommendations.append(rec)
        
        self.db.commit()
        return recommendations
    
    def approve_recommendation(
        self, recommendation_id: int, approved_by_id: int,
        approved: bool, rejection_reason: Optional[str] = None,
        implementation_notes: Optional[str] = None
    ) -> LearningRecommendation:
        rec = self.db.query(LearningRecommendation).filter(LearningRecommendation.id == recommendation_id).first()
        if not rec:
            raise NotFoundException("LearningRecommendation", str(recommendation_id))
        if rec.status != RecommendationStatus.PENDING:
            raise BadRequestException("Recommendation already processed")
        
        rec.approved_by_id = approved_by_id
        rec.approved_at = datetime.now(timezone.utc)
        
        if approved:
            rec.status = RecommendationStatus.APPROVED
            if implementation_notes:
                rec.implementation_notes = implementation_notes
        else:
            rec.status = RecommendationStatus.REJECTED
            rec.rejection_reason = rejection_reason
        
        self.db.commit()
        self.db.refresh(rec)
        return rec
    
    def get_pending_recommendations(self, limit: int = 20) -> List[LearningRecommendation]:
        return self.db.query(LearningRecommendation).filter(
            LearningRecommendation.status == RecommendationStatus.PENDING
        ).order_by(LearningRecommendation.priority.desc(), LearningRecommendation.confidence_score.desc()).limit(limit).all()
    
    def get_all_recommendations(
        self, status: Optional[str] = None, category: Optional[str] = None, limit: int = 50
    ) -> List[LearningRecommendation]:
        query = self.db.query(LearningRecommendation)
        if status:
            query = query.filter(LearningRecommendation.status == status)
        if category:
            query = query.filter(LearningRecommendation.category == category)
        return query.order_by(LearningRecommendation.created_at.desc()).limit(limit).all()
    
    def get_learning_summary(self) -> Dict[str, Any]:
        total = self.db.query(func.count(LearningRecommendation.id)).scalar() or 0
        pending = self.db.query(func.count(LearningRecommendation.id)).filter(
            LearningRecommendation.status == RecommendationStatus.PENDING
        ).scalar() or 0
        approved = self.db.query(func.count(LearningRecommendation.id)).filter(
            LearningRecommendation.status == RecommendationStatus.APPROVED
        ).scalar() or 0
        implemented = self.db.query(func.count(LearningRecommendation.id)).filter(
            LearningRecommendation.status == RecommendationStatus.IMPLEMENTED
        ).scalar() or 0
        
        top_categories = self.db.query(
            LearningRecommendation.category, func.count(LearningRecommendation.id)
        ).group_by(LearningRecommendation.category).order_by(func.count(LearningRecommendation.id).desc()).limit(5).all()
        
        avg_confidence = self.db.query(func.avg(LearningRecommendation.confidence_score)).scalar() or 0
        recent = self.get_all_recommendations(limit=5)
        
        return {
            "total_recommendations": total,
            "pending_recommendations": pending,
            "approved_recommendations": approved,
            "implemented_recommendations": implemented,
            "top_categories": [{"category": cat, "count": count} for cat, count in top_categories],
            "average_confidence": round(avg_confidence, 2),
            "recent_recommendations": recent
        }
