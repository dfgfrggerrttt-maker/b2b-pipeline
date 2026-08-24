"""User service"""

from sqlalchemy.orm import Session
from typing import Optional, List, Tuple, Dict, Any

from app.models.user import User, Role
from app.repositories.user_repository import UserRepository
from app.repositories.role_repository import RoleRepository
from app.core.security import get_password_hash, validate_password_strength
from app.core.exceptions import UserNotFoundException, EmailAlreadyExistsException, BadRequestException
from app.core.logging import get_logger

logger = get_logger(__name__)


class RoleRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, role_id: int):
        return self.db.query(Role).filter(Role.id == role_id).first()


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
        self.role_repo = RoleRepository(db)
    
    def get_user(self, user_id: int) -> User:
        user = self.user_repo.get(user_id)
        if not user:
            raise UserNotFoundException(str(user_id))
        return user
    
    def list_users(
        self, page: int = 1, per_page: int = 20,
        is_active: Optional[bool] = None, search: Optional[str] = None,
        sort_by: str = "created_at", sort_order: str = "desc"
    ) -> Tuple[List[User], int]:
        from sqlalchemy import or_, func
        query = self.db.query(User).filter(User.is_deleted == False)
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        if search:
            search_pattern = f"%{search.lower()}%"
            query = query.filter(
                or_(func.lower(User.email).like(search_pattern), func.lower(User.full_name).like(search_pattern))
            )
        sort_column = getattr(User, sort_by, User.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        total = query.count()
        offset = (page - 1) * per_page
        users = query.offset(offset).limit(per_page).all()
        return users, total
    
    def create_user(
        self, email: str, password: str, full_name: str,
        phone: Optional[str] = None, role_ids: Optional[List[int]] = None,
        is_active: bool = True
    ) -> User:
        existing = self.user_repo.get_by_email(email)
        if existing:
            raise EmailAlreadyExistsException()
        validate_password_strength(password)
        user = User(
            email=email.lower().strip(),
            hashed_password=get_password_hash(password),
            full_name=full_name.strip(),
            phone=phone, is_active=is_active
        )
        if role_ids:
            roles = self.db.query(Role).filter(Role.id.in_(role_ids)).all()
            user.roles = roles
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        logger.info(f"User created: {user.email}")
        return user
    
    def update_user(self, user_id: int, update_data: Dict[str, Any]) -> User:
        user = self.get_user(user_id)
        if "email" in update_data and update_data["email"] != user.email:
            existing = self.user_repo.get_by_email(update_data["email"])
            if existing:
                raise EmailAlreadyExistsException()
            user.email = update_data["email"].lower().strip()
        if "full_name" in update_data:
            user.full_name = update_data["full_name"].strip()
        if "phone" in update_data:
            user.phone = update_data["phone"]
        if "is_active" in update_data:
            user.is_active = update_data["is_active"]
        if "role_ids" in update_data:
            roles = self.db.query(Role).filter(Role.id.in_(update_data["role_ids"])).all()
            user.roles = roles
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def delete_user(self, user_id: int, soft: bool = True) -> bool:
        user = self.get_user(user_id)
        if user.is_superuser:
            raise BadRequestException("Cannot delete superuser")
        if soft:
            user.soft_delete()
            self.db.commit()
        else:
            self.db.delete(user)
            self.db.commit()
        return True
    
    def reset_password(self, user_id: int, new_password: str) -> User:
        user = self.get_user(user_id)
        validate_password_strength(new_password)
        user.hashed_password = get_password_hash(new_password)
        self.db.commit()
        self.db.refresh(user)
        return user
