"""Lead repository"""

from typing import Optional, List, Tuple
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_
import uuid

from app.models.lead import Lead
from app.repositories.base_repository import BaseRepository


class LeadRepository(BaseRepository[Lead]):
    def __init__(self, db: Session):
        super().__init__(Lead, db)
    
    def generate_lead_id(self) -> str:
        return f"LEAD-{uuid.uuid4().hex[:8].upper()}"
    
    def get_by_lead_id(self, lead_id: str) -> Optional[Lead]:
        return self.db.query(Lead).filter(
            Lead.lead_id == lead_id, Lead.is_deleted == False
        ).first()
    
    def get_with_relations(self, lead_db_id: int) -> Optional[Lead]:
        return self.db.query(Lead).options(
            joinedload(Lead.company),
            joinedload(Lead.matched_service),
            joinedload(Lead.owner),
            joinedload(Lead.scores),
            joinedload(Lead.service_matches),
            joinedload(Lead.opportunity),
            joinedload(Lead.demos)
        ).filter(Lead.id == lead_db_id, Lead.is_deleted == False).first()
    
    def get_by_company(self, company_id: int) -> List[Lead]:
        return self.db.query(Lead).filter(
            Lead.company_id == company_id, Lead.is_deleted == False
        ).order_by(Lead.created_at.desc()).all()
    
    def list_leads(
        self, page: int = 1, per_page: int = 20,
        status: Optional[str] = None, score_category: Optional[str] = None,
        owner_id: Optional[int] = None, company_id: Optional[int] = None,
        min_score: Optional[int] = None, search: Optional[str] = None,
        sort_by: str = "created_at", sort_order: str = "desc"
    ) -> Tuple[List[Lead], int]:
        query = self.db.query(Lead).filter(Lead.is_deleted == False)
        if status:
            query = query.filter(Lead.status == status)
        if score_category:
            query = query.filter(Lead.score_category == score_category)
        if owner_id:
            query = query.filter(Lead.owner_id == owner_id)
        if company_id:
            query = query.filter(Lead.company_id == company_id)
        if min_score is not None:
            query = query.filter(Lead.total_score >= min_score)
        if search:
            search_pattern = f"%{search.lower()}%"
            query = query.filter(
                or_(
                    func.lower(Lead.title).like(search_pattern),
                    func.lower(Lead.description).like(search_pattern)
                )
            )
        sort_column = getattr(Lead, sort_by, Lead.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        total = query.count()
        offset = (page - 1) * per_page
        items = query.offset(offset).limit(per_page).all()
        return items, total
    
    def get_stats(self) -> dict:
        total = self.db.query(Lead).filter(Lead.is_deleted == False).count()
        by_status = self.db.query(Lead.status, func.count(Lead.id)).filter(
            Lead.is_deleted == False
        ).group_by(Lead.status).all()
        by_category = self.db.query(Lead.score_category, func.count(Lead.id)).filter(
            Lead.is_deleted == False, Lead.score_category.isnot(None)
        ).group_by(Lead.score_category).all()
        avg_score = self.db.query(func.avg(Lead.total_score)).filter(
            Lead.is_deleted == False
        ).scalar() or 0
        won = self.db.query(Lead).filter(Lead.is_deleted == False, Lead.status == "won").count()
        lost = self.db.query(Lead).filter(Lead.is_deleted == False, Lead.status == "lost").count()
        closed = won + lost
        conversion_rate = (won / closed * 100) if closed > 0 else 0
        return {
            "total": total,
            "by_status": dict(by_status),
            "by_category": dict(by_category),
            "average_score": round(avg_score, 2),
            "conversion_rate": round(conversion_rate, 2),
            "won": won,
            "lost": lost
        }
