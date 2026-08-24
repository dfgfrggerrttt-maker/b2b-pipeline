"""Companies endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.company import (
    CompanyCreate, CompanyUpdate, CompanyResponse, CompanyListResponse
)
from app.schemas.common import PaginatedResponse, SuccessResponse
from app.services.company_service import CompanyService
from app.api.deps import (
    get_current_active_user, get_current_superuser,
    get_client_ip, get_user_agent
)
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.get("/stats")
def get_company_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get company statistics"""
    service = CompanyService(db)
    return service.get_stats()


@router.get("", response_model=PaginatedResponse[CompanyListResponse])
def list_companies(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    country_id: Optional[int] = None,
    industry_id: Optional[int] = None,
    city: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all companies"""
    service = CompanyService(db)
    companies, total = service.list_companies(
        page=page, per_page=per_page, country_id=country_id,
        industry_id=industry_id, city=city, search=search
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=companies, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/{company_id}", response_model=CompanyResponse)
def get_company(
    company_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get company by ID"""
    service = CompanyService(db)
    return service.get_company(company_id)


@router.post("", response_model=CompanyResponse, status_code=201)
def create_company(
    request: Request,
    company_data: CompanyCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new company"""
    service = CompanyService(db)
    data = company_data.model_dump()
    data["contacts"] = [c.model_dump() for c in company_data.contacts] if company_data.contacts else []
    company, was_duplicate = service.create_company(data)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.COMPANY_CREATE,
        resource=ResourceType.COMPANY, resource_id=str(company.id),
        details={"name": company.name, "was_duplicate": was_duplicate},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return company


@router.put("/{company_id}", response_model=CompanyResponse)
def update_company(
    company_id: int,
    request: Request,
    company_data: CompanyUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update company"""
    service = CompanyService(db)
    company = service.update_company(company_id, company_data.model_dump(exclude_unset=True))
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.COMPANY_UPDATE,
        resource=ResourceType.COMPANY, resource_id=str(company.id),
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return company


@router.delete("/{company_id}", response_model=SuccessResponse)
def delete_company(
    company_id: int,
    request: Request,
    soft: bool = Query(True),
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Delete company"""
    service = CompanyService(db)
    service.delete_company(company_id, soft=soft)
    return SuccessResponse(message="Company deleted successfully")
