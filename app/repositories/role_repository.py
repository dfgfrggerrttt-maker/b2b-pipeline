"""Role repository"""

from typing import Optional, List
from sqlalchemy.orm import Session
import json

from app.models.user import Role
from app.repositories.base_repository import BaseRepository


class RoleRepository(BaseRepository[Role]):
    def __init__(self, db: Session):
        super().__init__(Role, db)
    
    def get_by_name(self, name: str) -> Optional[Role]:
        return self.db.query(Role).filter(Role.name == name).first()
    
    def get_all_active(self) -> List[Role]:
        return self.db.query(Role).filter(Role.is_active == True).order_by(Role.name).all()
    
    def update_permissions(self, role_id: int, permissions: List[str]) -> Optional[Role]:
        role = self.get(role_id)
        if not role:
            return None
        role.permissions = json.dumps(permissions)
        self.db.commit()
        self.db.refresh(role)
        return role
