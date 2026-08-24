"""Company Intelligence repository"""

from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from app.models.company_intelligence import CompanyIntelligence
from app.repositories.base_repository import BaseRepository


class CompanyIntelligenceRepository(BaseRepository[CompanyIntelligence]):
    def __init__(self, db: Session):
        super().__init__(CompanyIntelligence, db)
    
    def get_by_company_id(self, company_id: int) -> Optional[CompanyIntelligence]:
        return self.db.query(CompanyIntelligence).filter(
            CompanyIntelligence.company_id == company_id
        ).order_by(CompanyIntelligence.created_at.desc()).first()
    
    def get_all_for_company(self, company_id: int) -> List[CompanyIntelligence]:
        return self.db.query(CompanyIntelligence).filter(
            CompanyIntelligence.company_id == company_id
        ).order_by(CompanyIntelligence.created_at.desc()).all()
