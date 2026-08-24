"""Demos endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.demo import DemoCreate, DemoResponse, DemoListResponse, PublicDemoResponse
from app.schemas.common import PaginatedResponse
from app.services.demo_generator_service import DemoGeneratorService
from app.api.deps import get_current_active_user, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/demos", tags=["Demos"])


@router.get("/stats")
def get_demo_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get demo statistics"""
    service = DemoGeneratorService(db)
    return service.get_stats()


@router.get("", response_model=PaginatedResponse[DemoListResponse])
def list_demos(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    lead_id: Optional[int] = None,
    company_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all demos"""
    service = DemoGeneratorService(db)
    items, total = service.list_demos(
        page=page, per_page=per_page, lead_id=lead_id, company_id=company_id
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/{demo_id}", response_model=DemoResponse)
def get_demo(
    demo_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get demo by ID"""
    service = DemoGeneratorService(db)
    return service.get_demo(demo_id)


@router.post("", response_model=DemoResponse, status_code=201)
def create_demo(
    request: Request,
    demo_data: DemoCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new demo"""
    service = DemoGeneratorService(db)
    demo = service.generate_demo(
        lead_id=demo_data.lead_id, company_id=demo_data.company_id,
        service_id=demo_data.service_id, title=demo_data.title,
        description=demo_data.description, template_type=demo_data.template_type,
        expires_in_days=demo_data.expires_in_days, created_by_id=current_user.id
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.DEMO_CREATE,
        resource=ResourceType.DEMO, resource_id=demo.demo_token,
        details={"title": demo.title, "template": demo.template_type},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return demo


@router.get("/public/{demo_token}", response_model=PublicDemoResponse)
def get_public_demo(
    demo_token: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """Get public demo (no authentication required)"""
    service = DemoGeneratorService(db)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=None, action=AuditAction.DEMO_VIEW,
        resource=ResourceType.DEMO, resource_id=demo_token,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return service.get_public_demo(demo_token)
