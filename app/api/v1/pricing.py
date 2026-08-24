"""Pricing endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database.session import get_db
from app.schemas.pricing import (
    PricingRuleCreate, PricingRuleUpdate, PricingRuleResponse,
    PriceCalculationRequest, PriceCalculationResponse
)
from app.repositories.pricing_rule_repository import PricingRuleRepository
from app.models.pricing_rule import PricingRule
from app.services.pricing_engine_service import PricingEngineService
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType
from app.core.exceptions import NotFoundException, ConflictException

router = APIRouter(prefix="/pricing", tags=["Pricing"])


@router.get("/calculate", response_model=PriceCalculationResponse)
def calculate_price_get(
    lead_id: int,
    service_id: Optional[int] = None,
    service_code: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Calculate price for a lead (GET)"""
    service = PricingEngineService(db)
    return service.calculate_price(
        lead_id=lead_id, service_id=service_id, service_code=service_code
    )


@router.post("/calculate", response_model=PriceCalculationResponse)
def calculate_price(
    request: Request,
    calc_request: PriceCalculationRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Calculate price for a lead (POST)"""
    service = PricingEngineService(db)
    result = service.calculate_price(
        lead_id=calc_request.lead_id,
        service_id=calc_request.service_id,
        service_code=calc_request.service_code,
        custom_discount=calc_request.custom_discount
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.PRICING_CALCULATE,
        resource=ResourceType.LEAD, resource_id=str(calc_request.lead_id),
        details={"service_code": calc_request.service_code, "recommended_price": result["recommended_price"]},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return result


@router.get("/rules", response_model=List[PricingRuleResponse])
def list_pricing_rules(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all pricing rules"""
    repo = PricingRuleRepository(db)
    return repo.get_active_rules()


@router.get("/rules/default", response_model=PricingRuleResponse)
def get_default_pricing_rule(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get default pricing rule"""
    repo = PricingRuleRepository(db)
    rule = repo.get_default()
    if not rule:
        raise NotFoundException("PricingRule", "default")
    return rule


@router.post("/rules", response_model=PricingRuleResponse, status_code=201)
def create_pricing_rule(
    request: Request,
    rule_data: PricingRuleCreate,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Create a new pricing rule"""
    repo = PricingRuleRepository(db)
    existing = repo.get_by_name(rule_data.name)
    if existing:
        raise ConflictException(f"Pricing rule with name '{rule_data.name}' already exists")
    
    rule = PricingRule(**rule_data.model_dump())
    rule = repo.create(rule)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.PRICING_RULE_CREATE,
        resource=ResourceType.PRICING_RULE, resource_id=str(rule.id),
        details={"name": rule.name},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return rule
