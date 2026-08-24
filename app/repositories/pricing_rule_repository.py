"""Pricing Rule repository"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.pricing_rule import PricingRule
from app.repositories.base_repository import BaseRepository


class PricingRuleRepository(BaseRepository[PricingRule]):
    def __init__(self, db: Session):
        super().__init__(PricingRule, db)
    
    def get_by_name(self, name: str) -> Optional[PricingRule]:
        return self.db.query(PricingRule).filter(PricingRule.name == name).first()
    
    def get_default(self) -> Optional[PricingRule]:
        return self.db.query(PricingRule).filter(
            PricingRule.is_default == True, PricingRule.is_active == True
        ).first()
    
    def get_applicable_rules(
        self, service_code: Optional[str] = None,
        country_code: Optional[str] = None, industry_code: Optional[str] = None
    ) -> List[PricingRule]:
        query = self.db.query(PricingRule).filter(PricingRule.is_active == True)
        rules = query.order_by(PricingRule.priority.desc()).all()
        applicable = []
        for rule in rules:
            applies = True
            if rule.service_code and rule.service_code != service_code:
                applies = False
            if rule.country_code and rule.country_code != country_code:
                applies = False
            if rule.industry_code and rule.industry_code != industry_code:
                applies = False
            if applies:
                applicable.append(rule)
        return applicable
    
    def get_most_specific_rule(
        self, service_code: Optional[str] = None,
        country_code: Optional[str] = None, industry_code: Optional[str] = None
    ) -> Optional[PricingRule]:
        rules = self.get_applicable_rules(service_code, country_code, industry_code)
        if not rules:
            return self.get_default()
        return rules[0]
    
    def get_active_rules(self) -> List[PricingRule]:
        return self.db.query(PricingRule).filter(
            PricingRule.is_active == True
        ).order_by(PricingRule.priority.desc()).all()
