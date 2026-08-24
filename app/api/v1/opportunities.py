"""Opportunities endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.opportunity import OpportunityResponse, OpportunityListResponse, OpportunityUpdate
from app.schemas.common import PaginatedResponse
from app.services.opportunity_detector_service import OpportunityDetectorService
from app.api.deps import get_current_active_user, get_client_ip, get_user_agent
from app.models.user import User

router = APIRouter(prefix="/opportunities", tags=["Opportunities"])


@router.get("", response_model=PaginatedResponse[OpportunityListResponse])
def list_opportunities(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    company_id: Optional[int] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all opportunities"""
    service = OpportunityDetectorService(db)
    items, total = service.list_opportunities(
        page=page, per_page=per_page, company_id=company_id, status=status
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/company/{company_id}/top")
def get_top_opportunities(
    company_id: int,
    limit: int = Query(3, ge=1, le=10),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get top opportunities for a company"""
    service = OpportunityDetectorService(db)
    return service.get_opportunities_for_company(company_id, limit)


@router.get("/{opportunity_id}", response_model=OpportunityResponse)
def get_opportunity(
    opportunity_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get opportunity by ID"""
    service = OpportunityDetectorService(db)
    from app.core.exceptions import NotFoundException
    opp = service.db.query(__import__('app.models.opportunity', fromlist=['Opportunity']).Opportunity).filter(
        __import__('app.models.opportunity', fromlist=['Opportunity']).Opportunity.id == opportunity_id
    ).first()
    if not opp:
        raise NotFoundException("Opportunity", str(opportunity_id))
    return opp
