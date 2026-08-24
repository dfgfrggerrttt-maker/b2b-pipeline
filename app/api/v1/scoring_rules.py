"""Scoring Rules endpoints"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.schemas.scoring_rule import ScoringRuleCreate, ScoringRuleUpdate, ScoringRuleResponse
from app.repositories.scoring_rule_repository import ScoringRuleRepository
from app.models.scoring_rule import ScoringRule
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType
from app.core.exceptions import NotFoundException, ConflictException

router = APIRouter(prefix="/scoring-rules", tags=["Scoring Rules"])


@router.get("", response_model=List[ScoringRuleResponse])
def list_scoring_rules(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all scoring rules"""
    repo = ScoringRuleRepository(db)
    return repo.get_active_rules()


@router.get("/default", response_model=ScoringRuleResponse)
def get_default_rule(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get default scoring rule"""
    repo = ScoringRuleRepository(db)
    rule = repo.get_default()
    if not rule:
        raise NotFoundException("ScoringRule", "default")
    return rule


@router.post("", response_model=ScoringRuleResponse, status_code=201)
def create_scoring_rule(
    request: Request,
    rule_data: ScoringRuleCreate,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Create a new scoring rule"""
    repo = ScoringRuleRepository(db)
    existing = repo.get_by_name(rule_data.name)
    if existing:
        raise ConflictException(f"Scoring rule with name '{rule_data.name}' already exists")
    
    rule = ScoringRule(**rule_data.model_dump())
    rule = repo.create(rule)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.SCORING_RULE_UPDATE,
        resource=ResourceType.SCORING_RULE, resource_id=str(rule.id),
        details={"action": "create", "name": rule.name},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return rule
