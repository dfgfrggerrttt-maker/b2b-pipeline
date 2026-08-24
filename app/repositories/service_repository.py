"""Service repository"""

from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
import uuid

from app.models.service import Service
from app.repositories.base_repository import BaseRepository


class ServiceRepository(BaseRepository[Service]):
    def __init__(self, db: Session):
        super().__init__(Service, db)
    
    def generate_service_id(self) -> str:
        return f"SVC-{uuid.uuid4().hex[:8].upper()}"
    
    def get_by_code(self, code: str) -> Optional[Service]:
        return self.db.query(Service).filter(
            Service.code == code.lower(), Service.is_deleted == False
        ).first()
    
    def get_all_active(self) -> List[Service]:
        return self.db.query(Service).filter(
            Service.is_active == True, Service.is_deleted == False
        ).order_by(Service.priority.desc(), Service.name).all()
    
    def get_by_category(self, category: str) -> List[Service]:
        return self.db.query(Service).filter(
            Service.category == category, Service.is_active == True,
            Service.is_deleted == False
        ).order_by(Service.name).all()
    
    def list_services(
        self, page: int = 1, per_page: int = 20,
        category: Optional[str] = None, is_active: Optional[bool] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Service], int]:
        query = self.db.query(Service).filter(Service.is_deleted == False)
        if category:
            query = query.filter(Service.category == category)
        if is_active is not None:
            query = query.filter(Service.is_active == is_active)
        if search:
            search_pattern = f"%{search.lower()}%"
            query = query.filter(
                or_(
                    func.lower(Service.name).like(search_pattern),
                    func.lower(Service.code).like(search_pattern)
                )
            )
        total = query.count()
        offset = (page - 1) * per_page
        items = query.order_by(Service.priority.desc(), Service.name).offset(offset).limit(per_page).all()
        return items, total
