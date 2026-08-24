"""Client repository"""

from typing import Optional, List, Tuple
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from datetime import datetime
import secrets

from app.models.client import Client
from app.repositories.base_repository import BaseRepository


class ClientRepository(BaseRepository[Client]):
    def __init__(self, db: Session):
        super().__init__(Client, db)
    
    def generate_client_token(self) -> str:
        return f"CLT-{secrets.token_urlsafe(24)}"
    
    def generate_client_number(self) -> str:
        count = self.db.query(Client).count()
        year = datetime.now().year
        return f"CLT-{year}-{str(count + 1).zfill(5)}"
    
    def get_by_token(self, client_token: str) -> Optional[Client]:
        return self.db.query(Client).filter(Client.client_token == client_token).first()
    
    def get_with_relations(self, client_id: int) -> Optional[Client]:
        return self.db.query(Client).options(
            joinedload(Client.company),
            joinedload(Client.owner),
            joinedload(Client.subscriptions),
            joinedload(Client.invoices),
            joinedload(Client.deliverables)
        ).filter(Client.id == client_id, Client.is_deleted == False).first()
    
    def list_clients(
        self, page: int = 1, per_page: int = 20,
        status: Optional[str] = None, owner_id: Optional[int] = None,
        search: Optional[str] = None, sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> Tuple[List[Client], int]:
        query = self.db.query(Client).filter(Client.is_deleted == False)
        if status:
            query = query.filter(Client.status == status)
        if owner_id:
            query = query.filter(Client.owner_id == owner_id)
        if search:
            search_pattern = f"%{search.lower()}%"
            query = query.filter(
                func.lower(Client.client_name).like(search_pattern) |
                func.lower(Client.contact_name).like(search_pattern)
            )
        sort_column = getattr(Client, sort_by, Client.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        total = query.count()
        offset = (page - 1) * per_page
        items = query.offset(offset).limit(per_page).all()
        return items, total
    
    def get_stats(self) -> dict:
        total = self.db.query(Client).filter(Client.is_deleted == False).count()
        by_status = self.db.query(Client.status, func.count(Client.id)).filter(
            Client.is_deleted == False
        ).group_by(Client.status).all()
        total_value = self.db.query(func.sum(Client.contract_value)).filter(
            Client.is_deleted == False
        ).scalar() or 0
        return {
            "total": total,
            "by_status": dict(by_status),
            "total_contract_value": round(total_value, 2)
        }
