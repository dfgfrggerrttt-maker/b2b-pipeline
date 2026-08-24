"""Service Catalog service"""

from sqlalchemy.orm import Session
from typing import Optional, List, Tuple, Dict, Any
import uuid

from app.models.service import Service
from app.repositories.service_repository import ServiceRepository
from app.core.exceptions import NotFoundException, ConflictException
from app.core.logging import get_logger

logger = get_logger(__name__)


class ServiceCatalogService:
    def __init__(self, db: Session):
        self.db = db
        self.service_repo = ServiceRepository(db)
    
    def get_service(self, service_id: int) -> Service:
        service = self.service_repo.get(service_id)
        if not service:
            raise NotFoundException("Service", str(service_id))
        return service
    
    def get_service_by_code(self, code: str) -> Service:
        service = self.service_repo.get_by_code(code)
        if not service:
            raise NotFoundException("Service", code)
        return service
    
    def list_services(
        self, page: int = 1, per_page: int = 20, **filters
    ) -> Tuple[List[Service], int]:
        return self.service_repo.list_services(page=page, per_page=per_page, **filters)
    
    def get_active_services(self) -> List[Service]:
        return self.service_repo.get_all_active()
    
    def create_service(self, data: Dict[str, Any]) -> Service:
        existing = self.service_repo.get_by_code(data["code"])
        if existing:
            raise ConflictException(f"Service with code '{data['code']}' already exists")
        service = Service(service_id=f"SVC-{uuid.uuid4().hex[:8].upper()}", **data)
        self.db.add(service)
        self.db.commit()
        self.db.refresh(service)
        logger.info(f"Service created: {service.code} - {service.name}")
        return service
    
    def get_categories(self) -> List[str]:
        from sqlalchemy import distinct
        results = self.db.query(distinct(Service.category)).filter(
            Service.is_active == True, Service.is_deleted == False
        ).all()
        return [r[0] for r in results]
