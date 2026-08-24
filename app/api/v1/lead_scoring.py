"""Lead Scoring endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.lead_score import LeadScoreResponse, ScoringBreakdown
from app.schemas.service_match import ServiceMatchResponse, ServiceMatchResult
from app.services.lead_scoring_service import LeadScoringService
from app.services.service_matching_service import ServiceMatchingService
from app.api.deps import get_current_active_user, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/leads", tags=["Lead Scoring & Matching"])


@router.post("/{lead_id}/score", response_model=LeadScoreResponse)
def score_lead(
    lead_id: int,
    request: Request,
    rule_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Score a lead"""
    service = LeadScoringService(db)
    score = service.score_lead(lead_id, rule_id)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.LEAD_SCORE,
        resource=ResourceType.LEAD_SCORE, resource_id=str(score.id),
        details={"lead_id": lead_id, "total_score": score.total_score, "category": score.score_category},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return score


@router.get("/{lead_id}/score/breakdown", response_model=ScoringBreakdown)
def get_scoring_breakdown(
    lead_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get detailed scoring breakdown"""
    service = LeadScoringService(db)
    return service.get_scoring_breakdown(lead_id)


@router.post("/{lead_id}/match")
def match_services(
    lead_id: int,
    request: Request,
    top_n: int = Query(3, ge=1, le=10),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Match services to a lead"""
    service = ServiceMatchingService(db)
    matches = service.match_services(lead_id, top_n)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.SERVICE_MATCH,
        resource=ResourceType.SERVICE_MATCH,
        details={"lead_id": lead_id, "matches_count": len(matches)},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return {"lead_id": lead_id, "total_matches": len(matches), "matches": matches}


@router.get("/{lead_id}/matches", response_model=ServiceMatchResult)
def get_service_matches(
    lead_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all service matches for a lead"""
    service = ServiceMatchingService(db)
    matches = service.get_matches_for_lead(lead_id)
    recommended = service.get_recommended_service(lead_id)
    return ServiceMatchResult(
        lead_id=lead_id, total_matches=len(matches),
        top_matches=matches, recommended_service=recommended
    )


@router.post("/{lead_id}/process")
def process_lead(
    lead_id: int,
    request: Request,
    rule_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Complete lead processing: score + match services"""
    scoring_service = LeadScoringService(db)
    score = scoring_service.score_lead(lead_id, rule_id)
    
    matching_service = ServiceMatchingService(db)
    matches = matching_service.match_services(lead_id, top_n=3)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.LEAD_SCORE,
        resource=ResourceType.LEAD, resource_id=str(lead_id),
        details={"action": "full_process", "score": score.total_score, "category": score.score_category, "matches": len(matches)},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return {
        "lead_id": lead_id,
        "score": {"total": score.total_score, "category": score.score_category},
        "matches": len(matches),
        "recommended_service": matches[0].match_metadata if matches else None
    }
