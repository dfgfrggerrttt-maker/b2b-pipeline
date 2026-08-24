"""Auth endpoints"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.auth import (
    LoginRequest, RegisterRequest, Token, UserResponse, ChangePasswordRequest
)
from app.services.auth_service import (
    authenticate_user, create_user_token, get_user_by_email,
    create_new_user
)
from app.api.deps import (
    get_current_active_user, get_client_ip, get_user_agent
)
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType
from app.core.config import settings
from app.core.exceptions import (
    InvalidCredentialsException, ForbiddenException, EmailAlreadyExistsException
)
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=Token)
def login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """Login endpoint"""
    user = authenticate_user(db, login_data.email, login_data.password)
    
    if not user:
        audit_service = AuditService(db)
        audit_service.log_action(
            user_id=None, action=AuditAction.USER_LOGIN,
            resource=ResourceType.USER,
            details={"email": login_data.email, "success": False},
            ip_address=get_client_ip(request),
            user_agent=get_user_agent(request)
        )
        raise InvalidCredentialsException()
    
    if not user.is_active:
        raise ForbiddenException("User account is inactive")
    
    access_token = create_user_token(user)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=user.id, action=AuditAction.USER_LOGIN,
        resource=ResourceType.USER, resource_id=str(user.id),
        details={"success": True},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/register", response_model=UserResponse)
def register(
    request: Request,
    register_data: RegisterRequest,
    db: Session = Depends(get_db)
):
    """Register endpoint"""
    existing_user = get_user_by_email(db, register_data.email)
    if existing_user:
        raise EmailAlreadyExistsException()
    
    user = create_new_user(
        db=db, email=register_data.email,
        password=register_data.password,
        full_name=register_data.full_name
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=user.id, action=AuditAction.USER_CREATE,
        resource=ResourceType.USER, resource_id=str(user.id),
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return user


@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """Get current user information"""
    return current_user
