"""Role service"""

from sqlalchemy.orm import Session
from typing import Optional, List, Tuple, Dict
import json

from app.models.user import Role
from app.repositories.role_repository import RoleRepository
from app.core.exceptions import NotFoundException, BadRequestException, ConflictException
from app.utils.permissions import PERMISSIONS
from app.core.logging import get_logger

logger = get_logger(__name__)


class RoleService:
    def __init__(self, db: Session):
        self.db = db
        self.role_repo = RoleRepository(db)
    
    def get_role(self, role_id: int) -> Role:
        role = self.role_repo.get(role_id)
        if not role:
            raise NotFoundException("Role", str(role_id))
        return role
    
    def list_roles(
        self, page: int = 1, per_page: int = 20,
        is_active: Optional[bool] = None
    ) -> Tuple[List[Role], int]:
        query = self.db.query(Role)
        if is_active is not None:
            query = query.filter(Role.is_active == is_active)
        total = query.count()
        offset = (page - 1) * per_page
        roles = query.order_by(Role.name.asc()).offset(offset).limit(per_page).all()
        return roles, total
    
    def create_role(
        self, name: str, display_name: Optional[str] = None,
        description: Optional[str] = None, permissions: Optional[List[str]] = None
    ) -> Role:
        existing = self.role_repo.get_by_name(name)
        if existing:
            raise ConflictException(f"Role with name '{name}' already exists")
        if permissions:
            invalid = [p for p in permissions if p not in PERMISSIONS]
            if invalid:
                raise BadRequestException(f"Invalid permissions: {', '.join(invalid)}")
        role = Role(
            name=name.lower().strip(),
            display_name=display_name or name.title(),
            description=description,
            permissions=json.dumps(permissions or []),
            is_system=False
        )
        self.db.add(role)
        self.db.commit()
        self.db.refresh(role)
        logger.info(f"Role created: {role.name}")
        return role
    
    def delete_role(self, role_id: int) -> bool:
        role = self.get_role(role_id)
        if role.is_system:
            raise BadRequestException("Cannot delete system role")
        if role.users:
            raise BadRequestException("Cannot delete role that is assigned to users")
        self.db.delete(role)
        self.db.commit()
        logger.info(f"Role deleted: {role.name}")
        return True
    
    def get_available_permissions(self) -> dict:
        return PERMISSIONS
