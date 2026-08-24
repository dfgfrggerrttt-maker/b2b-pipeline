"""Service Matching service"""

from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any

from app.models.lead import Lead
from app.models.service import Service
from app.models.service_match import ServiceMatch
from app.repositories.lead_repository import LeadRepository
from app.repositories.service_repository import ServiceRepository
from app.core.exceptions import NotFoundException
from app.core.logging import get_logger

logger = get_logger(__name__)


PROBLEM_SERVICE_MAP = {
    "website": ["business_website"],
    "booking": ["automated_booking"],
    "whatsapp": ["whatsapp_ai_assistant"],
    "reviews": ["google_review_automation"],
    "social": ["ai_marketing_content"],
}


class ServiceMatchingService:
    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.service_repo = ServiceRepository(db)
    
    def match_services(self, lead_id: int, top_n: int = 3) -> List[ServiceMatch]:
        lead = self.lead_repo.get_with_relations(lead_id)
        if not lead:
            raise NotFoundException("Lead", str(lead_id))
        
        services = self.service_repo.get_all_active()
        if not services:
            return []
        
        matches = []
        for service in services:
            match_score = self._calculate_match_score(lead, service)
            if match_score > 0:
                matches.append({
                    "service": service, "score": match_score,
                    "reasons": self._get_match_reasons(lead, service)
                })
        
        matches.sort(key=lambda x: x["score"], reverse=True)
        top_matches = matches[:top_n]
        
        service_matches = []
        for rank, match in enumerate(top_matches, start=1):
            service = match["service"]
            sm = ServiceMatch(
                lead_id=lead_id, service_id=service.id,
                rank=rank, match_score=match["score"],
                is_recommended=(rank == 1),
                match_reasons=match["reasons"],
                estimated_price=service.base_price,
                recommended_price=self._calculate_recommended_price(lead, service),
                estimated_roi=self._estimate_roi(lead, service),
                match_metadata={"service_code": service.code, "service_name": service.name}
            )
            self.db.add(sm)
            service_matches.append(sm)
        
        if service_matches:
            top = service_matches[0]
            lead.matched_service_id = top.service_id
            lead.matched_service_code = top.match_metadata.get("service_code")
            lead.matched_service_name = top.match_metadata.get("service_name")
            lead.recommended_price = top.recommended_price
            lead.monthly_price = top.service.monthly_price
        
        self.db.commit()
        for sm in service_matches:
            self.db.refresh(sm)
        
        logger.info(f"Matched {len(service_matches)} services to lead {lead.lead_id}")
        return service_matches
    
    def _calculate_match_score(self, lead: Lead, service: Service) -> float:
        score = 0.0
        company = lead.company
        opportunity = lead.opportunity
        
        if opportunity and opportunity.recommended_service_code == service.code:
            score += 40
        elif opportunity:
            category = self._extract_problem_category(opportunity)
            if category:
                related = PROBLEM_SERVICE_MAP.get(category, [])
                if service.code in related:
                    score += 30
        
        target_industries = service.get_target_industries_list()
        if target_industries:
            if company.industry and company.industry.code in target_industries:
                score += 25
        else:
            score += 15
        
        score += min(10, service.priority)
        return min(100, score)
    
    def _extract_problem_category(self, opportunity) -> Optional[str]:
        if opportunity.opportunity_metadata:
            category = opportunity.opportunity_metadata.get("category")
            if category: return category
        if opportunity.finding and opportunity.finding.category:
            return opportunity.finding.category
        title_lower = (opportunity.title or "").lower()
        if "website" in title_lower: return "website"
        if "booking" in title_lower or "حجز" in title_lower: return "booking"
        if "whatsapp" in title_lower: return "whatsapp"
        if "review" in title_lower: return "reviews"
        if "social" in title_lower: return "social"
        return None
    
    def _get_match_reasons(self, lead: Lead, service: Service) -> Dict[str, Any]:
        reasons = {}
        company = lead.company
        if lead.opportunity and lead.opportunity.recommended_service_code == service.code:
            reasons["problem_fit"] = "Directly recommended"
        target_industries = service.get_target_industries_list()
        if target_industries:
            if company.industry and company.industry.code in target_industries:
                reasons["industry_fit"] = f"Designed for {company.industry.name_en}"
        else:
            reasons["industry_fit"] = "Suitable for all industries"
        return reasons
    
    def _calculate_recommended_price(self, lead: Lead, service: Service) -> float:
        base = service.base_price
        if lead.total_score >= 90:
            return min(service.maximum_price, base * 1.15)
        elif lead.total_score >= 70:
            return base
        elif lead.total_score >= 40:
            return max(service.minimum_price, base * 0.9)
        return max(service.minimum_price, base * 0.8)
    
    def _estimate_roi(self, lead: Lead, service: Service) -> float:
        complexity_roi = {"low": 150.0, "medium": 200.0, "high": 300.0}
        base_roi = complexity_roi.get(service.complexity, 150.0)
        if lead.total_score >= 90: return base_roi * 1.2
        elif lead.total_score >= 70: return base_roi
        return base_roi * 0.8
    
    def get_matches_for_lead(self, lead_id: int) -> List[ServiceMatch]:
        return self.db.query(ServiceMatch).filter(
            ServiceMatch.lead_id == lead_id
        ).order_by(ServiceMatch.rank).all()
    
    def get_recommended_service(self, lead_id: int) -> Optional[ServiceMatch]:
        return self.db.query(ServiceMatch).filter(
            ServiceMatch.lead_id == lead_id, ServiceMatch.is_recommended == True
        ).first()
