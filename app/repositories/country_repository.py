"""Country repository"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.country import Country
from app.repositories.base_repository import BaseRepository


class CountryRepository(BaseRepository[Country]):
    def __init__(self, db: Session):
        super().__init__(Country, db)
    
    def get_by_code(self, code: str) -> Optional[Country]:
        return self.db.query(Country).filter(Country.code == code.upper()).first()
    
    def get_all_active(self) -> List[Country]:
        return self.db.query(Country).filter(Country.is_active == True).order_by(Country.name_en).all()
