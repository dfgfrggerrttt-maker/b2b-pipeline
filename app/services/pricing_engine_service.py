"""Pricing Engine service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any

from app.models.lead import Lead
from app.models.service import Service
from app.models.pricing_rule import PricingRule
from app.repositories.lead_repository import LeadRepository
from app.repositories.service_repository import ServiceRepository
from app.repositories.pricing_rule_repository import PricingRuleRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.constants import ScoreCategory
from app.core.logging import get_logger

logger = get_logger(__name__)


class PricingEngineService:
    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.service_repo = ServiceRepository(db)
        self.pricing_rule_repo = PricingRuleRepository(db)
    
    def _get_default_pricing_rule(self) -> PricingRule:
        rule = self.db.query(PricingRule).filter(
            PricingRule.is_default == True, PricingRule.is_active == True
        ).first()
        if not rule:
            rule = PricingRule(
                name="default", description="Default pricing rule",
                hot_lead_multiplier=1.15, warm_lead_multiplier=1.0,
                medium_lead_multiplier=0.9, low_lead_multiplier=0.8,
                max_discount_percentage=30.0, min_price_percentage=50.0,
                priority=0, is_default=True, is_active=True
            )
            self.db.add(rule)
            self.db.commit()
            self.db.refresh(rule)
        return rule
    
    def calculate_price(
        self, lead_id: int, service_id: Optional[int] = None,
        service_code: Optional[str] = None, custom_discount: Optional[float] = None
    ) -> Dict[str, Any]:
        lead = self.lead_repo.get_with_relations(lead_id)
        if not lead:
            raise NotFoundException("Lead", str(lead_id))
        
        service = None
        if service_code:
            service = self.service_repo.get_by_code(service_code)
        elif service_id:
            service = self.service_repo.get(service_id)
        elif lead.matched_service:
            service = lead.matched_service
        else:
            raise BadRequestException("No service specified or matched")
        
        if not service:
            raise NotFoundException("Service", str(service_id or service_code))
        
        company = lead.company
        rule = self.pricing_rule_repo.get_most_specific_rule(
            service_code=service.code,
            country_code=company.country.code if company.country else None,
            industry_code=company.industry.code if company.industry else None
        )
        if not rule:
            rule = self._get_default_pricing_rule()
        
        base_price = service.base_price
        score_category = lead.score_category or ScoreCategory.MEDIUM
        multiplier = rule.get_multiplier_for_score_category(score_category)
        
        price_after_multiplier = base_price * multiplier
        
        discount_applied = 0
        if custom_discount is not None:
            if custom_discount < 0 or custom_discount > rule.max_discount_percentage:
                raise BadRequestException(f"Discount must be 0-{rule.max_discount_percentage}%")
            discount_applied = custom_discount
            price_after_discount = price_after_multiplier * (1 - discount_applied / 100)
        else:
            price_after_discount = price_after_multiplier
        
        minimum_allowed = service.minimum_price
        min_absolute = base_price * (rule.min_price_percentage / 100)
        minimum_allowed = max(minimum_allowed, min_absolute)
        
        recommended_price = max(price_after_discount, minimum_allowed)
        recommended_price = min(recommended_price, service.maximum_price)
        recommended_price = round(recommended_price, 2)
        
        notes = [
            f"Base price: ${base_price}",
            f"Lead category: {score_category}",
            f"Multiplier: {multiplier}x",
            f"Pricing rule: {rule.name}"
        ]
        if discount_applied > 0:
            notes.append(f"Custom discount: {discount_applied}%")
        
        return {
            "lead_id": lead_id,
            "service_code": service.code,
            "service_name": service.name,
            "base_price": base_price,
            "recommended_price": recommended_price,
            "minimum_allowed_price": minimum_allowed,
            "maximum_price": service.maximum_price,
            "monthly_price": service.monthly_price,
            "discount_applied": discount_applied,
            "currency": service.currency,
            "pricing_rule_used": rule.name,
            "calculation_notes": "; ".join(notes)
        }
