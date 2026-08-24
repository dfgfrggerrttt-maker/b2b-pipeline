"""Proposal repository"""

from typing import Optional, List, Tuple
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from datetime import datetime, timezone
import secrets

from app.models.proposal import Proposal
from app.repositories.base_repository import BaseRepository


class ProposalRepository(BaseRepository[Proposal]):
    def __init__(self, db: Session):
        super().__init__(Proposal, db)
    
    def generate_proposal_token(self) -> str:
        return f"PROP-{secrets.token_urlsafe(24)}"
    
    def generate_proposal_number(self) -> str:
        count = self.db.query(Proposal).count()
        year = datetime.now().year
        return f"PRP-{year}-{str(count + 1).zfill(5)}"
    
    def get_by_token(self, proposal_token: str) -> Optional[Proposal]:
        return self.db.query(Proposal).filter(Proposal.proposal_token == proposal_token).first()
    
    def get_by_number(self, proposal_number: str) -> Optional[Proposal]:
        return self.db.query(Proposal).filter(Proposal.proposal_number == proposal_number).first()
    
    def get_with_relations(self, proposal_id: int) -> Optional[Proposal]:
        return self.db.query(Proposal).options(
            joinedload(Proposal.lead),
            joinedload(Proposal.company),
            joinedload(Proposal.client),
            joinedload(Proposal.service)
        ).filter(Proposal.id == proposal_id, Proposal.is_deleted == False).first()
    
    def list_proposals(
        self, page: int = 1, per_page: int = 20,
        status: Optional[str] = None, lead_id: Optional[int] = None,
        client_id: Optional[int] = None, sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> Tuple[List[Proposal], int]:
        query = self.db.query(Proposal).filter(Proposal.is_deleted == False)
        if status:
            query = query.filter(Proposal.status == status)
        if lead_id:
            query = query.filter(Proposal.lead_id == lead_id)
        if client_id:
            query = query.filter(Proposal.client_id == client_id)
        sort_column = getattr(Proposal, sort_by, Proposal.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        total = query.count()
        offset = (page - 1) * per_page
        items = query.offset(offset).limit(per_page).all()
        return items, total
    
    def record_view(self, proposal_id: int):
        proposal = self.db.query(Proposal).filter(Proposal.id == proposal_id).first()
        if proposal:
            proposal.view_count = (proposal.view_count or 0) + 1
            proposal.last_viewed_at = datetime.now(timezone.utc)
            if proposal.status == "sent":
                proposal.status = "viewed"
            self.db.commit()
    
    def get_stats(self) -> dict:
        total = self.db.query(Proposal).filter(Proposal.is_deleted == False).count()
        by_status = self.db.query(Proposal.status, func.count(Proposal.id)).filter(
            Proposal.is_deleted == False
        ).group_by(Proposal.status).all()
        total_views = self.db.query(func.sum(Proposal.view_count)).scalar() or 0
        return {
            "total": total,
            "by_status": dict(by_status),
            "total_views": total_views,
            "average_views": round(total_views / total, 2) if total > 0 else 0
        }
