"""Scoring Rule repository"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.scoring_rule import ScoringRule
from app.repositories.base_repository import BaseRepository


class ScoringRuleRepository(BaseRepository[ScoringRule]):
    def __init__(self, db: Session):
        super().__init__(ScoringRule, db)
    
    def get_by_name(self, name: str) -> Optional[ScoringRule]:
        return self.db.query(ScoringRule).filter(ScoringRule.name == name).first()
    
    def get_default(self) -> Optional[ScoringRule]:
        return self.db.query(ScoringRule).filter(
            ScoringRule.is_default == True, ScoringRule.is_active == True
        ).first()
    
    def get_active_rules(self) -> List[ScoringRule]:
        return self.db.query(ScoringRule).filter(
            ScoringRule.is_active == True
        ).order_by(ScoringRule.name).all()
