"""Demo repository"""

from typing import Optional, List, Tuple
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from datetime import datetime, timezone
import secrets

from app.models.demo import Demo
from app.repositories.base_repository import BaseRepository


class DemoRepository(BaseRepository[Demo]):
    def __init__(self, db: Session):
        super().__init__(Demo, db)
    
    def generate_demo_token(self) -> str:
        return f"DEMO-{secrets.token_urlsafe(32)}"
    
    def get_by_token(self, demo_token: str) -> Optional[Demo]:
        return self.db.query(Demo).filter(Demo.demo_token == demo_token).first()
    
    def get_accessible_by_token(self, demo_token: str) -> Optional[Demo]:
        demo = self.get_by_token(demo_token)
        if demo and demo.is_accessible():
            return demo
        return None
    
    def list_demos(
        self, page: int = 1, per_page: int = 20,
        lead_id: Optional[int] = None, company_id: Optional[int] = None,
        is_active: Optional[bool] = None, template_type: Optional[str] = None,
        sort_by: str = "created_at", sort_order: str = "desc"
    ) -> Tuple[List[Demo], int]:
        query = self.db.query(Demo)
        if lead_id:
            query = query.filter(Demo.lead_id == lead_id)
        if company_id:
            query = query.filter(Demo.company_id == company_id)
        if is_active is not None:
            query = query.filter(Demo.is_active == is_active)
        if template_type:
            query = query.filter(Demo.template_type == template_type)
        sort_column = getattr(Demo, sort_by, Demo.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        total = query.count()
        offset = (page - 1) * per_page
        items = query.offset(offset).limit(per_page).all()
        return items, total
    
    def record_view(self, demo_id: int, ip_address: str = None, user_agent: str = None):
        demo = self.db.query(Demo).filter(Demo.id == demo_id).first()
        if demo:
            demo.view_count = (demo.view_count or 0) + 1
            demo.last_viewed_at = datetime.now(timezone.utc)
            if demo.is_active and demo.status if hasattr(demo, 'status') else True:
                pass
            self.db.commit()
    
    def record_cta_click(self, demo_id: int, ip_address: str = None, user_agent: str = None):
        demo = self.db.query(Demo).filter(Demo.id == demo_id).first()
        if demo:
            demo.cta_click_count = (demo.cta_click_count or 0) + 1
            demo.last_cta_click_at = datetime.now(timezone.utc)
            self.db.commit()
    
    def get_stats(self) -> dict:
        now = datetime.now(timezone.utc)
        total = self.db.query(Demo).count()
        active = self.db.query(Demo).filter(Demo.is_active == True, Demo.expires_at > now).count()
        total_views = self.db.query(func.sum(Demo.view_count)).scalar() or 0
        total_cta = self.db.query(func.sum(Demo.cta_click_count)).scalar() or 0
        avg_views = total_views / total if total > 0 else 0
        ctr = (total_cta / total_views * 100) if total_views > 0 else 0
        return {
            "total_demos": total,
            "active_demos": active,
            "expired_demos": total - active,
            "total_views": total_views,
            "total_cta_clicks": total_cta,
            "average_views_per_demo": round(avg_views, 2),
            "click_through_rate": round(ctr, 2)
        }
