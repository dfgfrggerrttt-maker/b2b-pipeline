"""Market Intelligence endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database.session import get_db
from app.schemas.market_intelligence import MarketInsightResponse, MarketIntelligenceSummary
from app.schemas.learning import (
    LearningRecommendationResponse, RecommendationApproval, LearningSummary
)
from app.services.market_intelligence_service import MarketIntelligenceService
from app.services.self_learning_service import SelfLearningService
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/market-intelligence", tags=["Market Intelligence"])


@router.get("/summary", response_model=MarketIntelligenceSummary)
def get_market_summary(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get market intelligence summary"""
    service = MarketIntelligenceService(db)
    return service.get_market_intelligence_summary(days)


@router.post("/generate-insights")
def generate_insights(
    request: Request,
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Generate market insights (admin only)"""
    service = MarketIntelligenceService(db)
    insights = service.generate_insights(days)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.INSIGHT_GENERATE,
        resource=ResourceType.MARKET_INSIGHT,
        details={"days": days, "count": len(insights)},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return {"generated": len(insights), "days": days}


@router.get("/insights", response_model=List[MarketInsightResponse])
def list_insights(
    insight_type: Optional[str] = None,
    segment_type: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List market insights"""
    from app.repositories.market_intelligence_repository import MarketIntelligenceRepository
    repo = MarketIntelligenceRepository(db)
    return repo.get_latest_insights(insight_type, segment_type, limit)


@router.get("/recommendations/summary", response_model=LearningSummary)
def get_learning_summary(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get learning engine summary"""
    service = SelfLearningService(db)
    return service.get_learning_summary()


@router.get("/recommendations", response_model=List[LearningRecommendationResponse])
def list_recommendations(
    status: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List recommendations"""
    service = SelfLearningService(db)
    return service.get_all_recommendations(status, category, limit)


@router.get("/recommendations/pending", response_model=List[LearningRecommendationResponse])
def get_pending_recommendations(
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get pending recommendations"""
    service = SelfLearningService(db)
    return service.get_pending_recommendations(limit)


@router.post("/recommendations/generate")
def generate_recommendations(
    request: Request,
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Generate recommendations (admin only)"""
    service = SelfLearningService(db)
    recommendations = service.generate_recommendations(days)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.INSIGHT_GENERATE,
        resource=ResourceType.LEARNING_RECOMMENDATION,
        details={"days": days, "count": len(recommendations)},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return {"generated": len(recommendations), "days": days}


@router.post("/recommendations/{recommendation_id}/approve", response_model=LearningRecommendationResponse)
def approve_recommendation(
    recommendation_id: int,
    request: Request,
    approval: RecommendationApproval,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Approve or reject a recommendation"""
    service = SelfLearningService(db)
    rec = service.approve_recommendation(
        recommendation_id=recommendation_id,
        approved_by_id=current_user.id,
        approved=approval.approved,
        rejection_reason=approval.rejection_reason,
        implementation_notes=approval.implementation_notes
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id,
        action=AuditAction.RECOMMENDATION_APPROVE if approval.approved else AuditAction.RECOMMENDATION_REJECT,
        resource=ResourceType.LEARNING_RECOMMENDATION,
        resource_id=str(recommendation_id),
        details={"approved": approval.approved},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return rec
