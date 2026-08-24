"""API dependencies"""

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.models.token_blacklist import TokenBlacklist
from app.core.exceptions import UnauthorizedException, ForbiddenException, TokenRevokedException
from app.core.logging import get_logger
from datetime import datetime

logger = get_logger(__name__)
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user with token revocation check"""
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        raise UnauthorizedException("Invalid token")
    
    # Check if token is revoked
    jti = payload.get("jti")
    if jti:
        revoked_token = db.query(TokenBlacklist).filter(TokenBlacklist.jti == jti).first()
        if revoked_token:
            raise TokenRevokedException()
    
    # Check token expiration
    exp = payload.get("exp")
    if exp and datetime.fromtimestamp(exp) < datetime.utcnow():
        raise UnauthorizedException("Token expired")
    
    email = payload.get("sub")
    if email is None:
        raise UnauthorizedException("Invalid token payload")
    
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise UnauthorizedException("User not found")
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user"""
    if not current_user.is_active:
        raise ForbiddenException("User account is inactive")
    return current_user


async def get_current_superuser(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Get current superuser"""
    if not current_user.is_superuser:
        raise ForbiddenException("Not authorized to perform this action")
    return current_user


def get_client_ip(request: Request) -> str:
    """Get client IP address"""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0]
    return request.client.host if request.client else "unknown"


def get_user_agent(request: Request) -> str:
    """Get user agent"""
    return request.headers.get("User-Agent", "unknown")
