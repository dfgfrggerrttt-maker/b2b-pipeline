"""Auth service"""

from sqlalchemy.orm import Session
from typing import Optional
from datetime import timedelta

from app.models.user import User
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.config import settings


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_user_token(user: User) -> str:
    access_token_expires = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    return create_access_token(
        data={"sub": user.email, "user_id": user.id},
        expires_delta=access_token_expires
    )


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email, User.is_deleted == False).first()


def create_new_user(db: Session, email: str, password: str, full_name: str) -> User:
    hashed_password = get_password_hash(password)
    user = User(
        email=email.lower().strip(),
        hashed_password=hashed_password,
        full_name=full_name.strip()
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
