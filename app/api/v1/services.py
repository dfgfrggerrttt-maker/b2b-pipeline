"""Services endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database.session import get_db
from app.schemas.service import ServiceCreate, ServiceUpdate, ServiceResponse, ServiceListResponse
from app.schemas.common import PaginatedResponse, SuccessResponse
from app.services.service_catalog_service import ServiceCatalogService
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/services", tags=["Services"])


@router.get("/categories")
def list_categories(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all service categories"""
    service = ServiceCatalogService(db)
    return service.get_categories()


@router.get("/active", response_model=List[ServiceListResponse])
def list_active_services(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all active services"""
    service = ServiceCatalogService(db)
    return service.get_active_services()


@router.get("", response_model=PaginatedResponse[ServiceListResponse])
def list_services(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all services"""
    service = ServiceCatalogService(db)
    items, total = service.list_services(
        page=page, per_page=per_page, category=category,
        is_active=is_active, search=search
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/code/{code}", response_model=ServiceResponse)
def get_service_by_code(
    code: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get service by code"""
    service = ServiceCatalogService(db)
    return service.get_service_by_code(code)


@router.get("/{service_id}", response_model=ServiceResponse)
def get_service(
    service_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get service by ID"""
    service = ServiceCatalogService(db)
    return service.get_service(service_id)


@router.post("", response_model=ServiceResponse, status_code=201)
def create_service(
    request: Request,
    service_data: ServiceCreate,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Create a new service"""
    service = ServiceCatalogService(db)
    new_service = service.create_service(service_data.model_dump())
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.SERVICE_CREATE,
        resource=ResourceType.SERVICE, resource_id=new_service.service_id,
        details={"code": new_service.code, "name": new_service.name},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return new_service
