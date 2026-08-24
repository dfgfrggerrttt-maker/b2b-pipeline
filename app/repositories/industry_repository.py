"""Industry repository"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.industry import Industry
from app.repositories.base_repository import BaseRepository


class IndustryRepository(BaseRepository[Industry]):
    def __init__(self, db: Session):
        super().__init__(Industry, db)
    
    def get_by_code(self, code: str) -> Optional[Industry]:
        return self.db.query(Industry).filter(Industry.code == code.lower()).first()
    
    def get_all_active(self, country_id: Optional[int] = None) -> List[Industry]:
        query = self.db.query(Industry).filter(Industry.is_active == True)
        if country_id:
            query = query.filter((Industry.country_id == country_id) | (Industry.country_id == None))
        return query.order_by(Industry.priority.desc(), Industry.name_en).all()
    
    def get_by_country(self, country_id: int) -> List[Industry]:
        return self.db.query(Industry).filter(Industry.country_id == country_id, Industry.is_active == True).order_by(Industry.name_en).all()
