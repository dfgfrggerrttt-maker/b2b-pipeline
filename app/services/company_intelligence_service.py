"""Company Intelligence service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime, timezone

from app.models.company_intelligence import CompanyIntelligence
from app.models.company import Company
from app.repositories.company_intelligence_repository import CompanyIntelligenceRepository
from app.repositories.company_repository import CompanyRepository
from app.core.exceptions import NotFoundException
from app.core.logging import get_logger

logger = get_logger(__name__)


class CompanyIntelligenceRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_company_id(self, company_id: int) -> Optional[CompanyIntelligence]:
        return self.db.query(CompanyIntelligence).filter(
            CompanyIntelligence.company_id == company_id
        ).order_by(CompanyIntelligence.created_at.desc()).first()


class CompanyIntelligenceService:
    def __init__(self, db: Session):
        self.db = db
        self.intelligence_repo = CompanyIntelligenceRepository(db)
        self.company_repo = CompanyRepository(db)
    
    def build_intelligence(self, company_id: int) -> CompanyIntelligence:
        company = self.company_repo.get_with_relations(company_id)
        if not company:
            raise NotFoundException("Company", str(company_id))
        
        has_website = bool(company.website)
        has_whatsapp = bool(company.whatsapp or company.phone)
        has_facebook = bool(company.facebook_url)
        has_instagram = bool(company.instagram_url)
        has_twitter = bool(company.twitter_url)
        has_linkedin = bool(company.linkedin_url)
        has_tiktok = bool(company.tiktok_url)
        has_google_business = bool(company.google_business_url or company.google_place_id)
        
        digital_score = self._calculate_digital_score({
            "has_website": has_website, "has_whatsapp": has_whatsapp,
            "has_facebook": has_facebook, "has_instagram": has_instagram,
            "has_twitter": has_twitter, "has_linkedin": has_linkedin,
            "has_tiktok": has_tiktok, "has_google_business": has_google_business,
            "google_rating": company.rating, "google_review_count": company.review_count or 0
        })
        
        opportunity_score = self._calculate_opportunity_score({
            "has_website": has_website, "has_whatsapp": has_whatsapp,
            "has_booking": False, "has_google_business": has_google_business,
            "google_rating": company.rating, "google_review_count": company.review_count or 0,
            "social_count": sum([has_facebook, has_instagram, has_twitter, has_linkedin, has_tiktok])
        })
        
        snapshot_data = {
            "company_name": company.name,
            "industry": company.industry.code if company.industry else None,
            "country": company.country.code if company.country else None,
            "city": company.city,
            "analyzed_at": datetime.now(timezone.utc).isoformat()
        }
        
        intelligence = CompanyIntelligence(
            company_id=company_id,
            has_website=has_website, has_whatsapp=has_whatsapp,
            has_booking=False, has_contact_form=False,
            has_pricing=False, has_services_page=False,
            has_facebook=has_facebook, has_instagram=has_instagram,
            has_twitter=has_twitter, has_linkedin=has_linkedin,
            has_tiktok=has_tiktok, has_google_business=has_google_business,
            google_rating=company.rating,
            google_review_count=company.review_count or 0,
            digital_score=digital_score, opportunity_score=opportunity_score,
            snapshot_data=snapshot_data,
            last_analyzed_at=datetime.now(timezone.utc),
            analysis_version="1.0"
        )
        
        self.db.add(intelligence)
        self.db.commit()
        self.db.refresh(intelligence)
        logger.info(f"Intelligence built for {company.name}: digital={digital_score}, opportunity={opportunity_score}")
        return intelligence
    
    def _calculate_digital_score(self, data: Dict[str, Any]) -> int:
        score = 0
        if data.get("has_website"): score += 25
        if data.get("has_google_business"):
            score += 15
            if data.get("google_rating") and data["google_rating"] >= 4.0:
                score += 5
        social_count = sum([
            bool(data.get("has_facebook")), bool(data.get("has_instagram")),
            bool(data.get("has_twitter")), bool(data.get("has_linkedin")),
            bool(data.get("has_tiktok"))
        ])
        score += min(25, social_count * 5)
        if data.get("has_whatsapp"): score += 15
        review_count = data.get("google_review_count", 0) or 0
        if review_count >= 50: score += 15
        elif review_count >= 20: score += 10
        elif review_count >= 10: score += 5
        return min(100, score)
    
    def _calculate_opportunity_score(self, data: Dict[str, Any]) -> int:
        score = 0
        if not data.get("has_website"): score += 30
        if not data.get("has_whatsapp"): score += 20
        if not data.get("has_booking"): score += 20
        if not data.get("has_google_business"): score += 15
        review_count = data.get("google_review_count", 0) or 0
        if review_count < 10: score += 15
        elif review_count < 50: score += 8
        social_count = data.get("social_count", 0) or 0
        if social_count == 0: score += 10
        elif social_count < 2: score += 5
        return min(100, score)
    
    def get_latest_intelligence(self, company_id: int) -> Optional[CompanyIntelligence]:
        return self.intelligence_repo.get_by_company_id(company_id)
