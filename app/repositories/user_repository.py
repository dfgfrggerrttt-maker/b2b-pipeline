"""User repository"""

from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(User, db)
    
    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(
            User.email == email,
            User.is_deleted == False
        ).first()
    
    def get_active_users(self, skip: int = 0, limit: int = 100):
        return self.db.query(User).filter(
            User.is_active == True,
            User.is_deleted == False
        ).offset(skip).limit(limit).all()
