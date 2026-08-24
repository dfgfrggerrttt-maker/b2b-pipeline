"""Clients endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
from datetime import datetime

from app.database.session import get_db
from app.schemas.client import ClientCreate, ClientUpdate, ClientResponse, ClientListResponse
from app.schemas.common import PaginatedResponse
from app.services.client_service import ClientService
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/clients", tags=["Clients"])


class ConvertLeadRequest(BaseModel):
    proposal_id: Optional[int] = None
    portal_password: Optional[str] = None
    contract_start: Optional[datetime] = None
    contract_end: Optional[datetime] = None
    contract_value: Optional[float] = None
    notes: Optional[str] = None


@router.get("/stats")
def get_client_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get client statistics"""
    service = ClientService(db)
    return service.get_stats()


@router.get("", response_model=PaginatedResponse[ClientListResponse])
def list_clients(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    owner_id: Optional[int] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all clients"""
    service = ClientService(db)
    items, total = service.list_clients(
        page=page, per_page=per_page, status=status,
        owner_id=owner_id, search=search
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get client by ID"""
    service = ClientService(db)
    return service.get_client(client_id)


@router.post("", response_model=ClientResponse, status_code=201)
def create_client(
    request: Request,
    client_data: ClientCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new client"""
    service = ClientService(db)
    client = service.create_client(
        client_name=client_data.client_name,
        contact_name=client_data.contact_name,
        contact_email=client_data.contact_email,
        contact_phone=client_data.contact_phone,
        company_id=client_data.company_id,
        owner_id=client_data.owner_id or current_user.id,
        portal_password=client_data.portal_password,
        enable_portal=client_data.enable_portal,
        contract_start=client_data.contract_start,
        contract_end=client_data.contract_end,
        contract_value=client_data.contract_value,
        notes=client_data.notes
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.CLIENT_CREATE,
        resource=ResourceType.CLIENT, resource_id=client.client_number,
        details={"name": client.client_name},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return client


@router.post("/{lead_id}/convert", response_model=ClientResponse)
def convert_lead_to_client(
    lead_id: int,
    request: Request,
    convert_data: ConvertLeadRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Convert a lead to a client"""
    service = ClientService(db)
    client = service.convert_lead_to_client(
        lead_id=lead_id,
        proposal_id=convert_data.proposal_id,
        owner_id=current_user.id,
        portal_password=convert_data.portal_password,
        contract_start=convert_data.contract_start,
        contract_end=convert_data.contract_end,
        contract_value=convert_data.contract_value,
        notes=convert_data.notes
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.CLIENT_CREATE,
        resource=ResourceType.CLIENT, resource_id=client.client_number,
        details={"lead_id": lead_id, "proposal_id": convert_data.proposal_id, "action": "convert_from_lead"},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return client


@router.put("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: int,
    request: Request,
    client_data: ClientUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update client"""
    service = ClientService(db)
    client = service.update_client(client_id, client_data.model_dump(exclude_unset=True))
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.CLIENT_UPDATE,
        resource=ResourceType.CLIENT, resource_id=client.client_number,
        details=client_data.model_dump(exclude_unset=True),
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return client
