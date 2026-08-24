"""Lead Scoring service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List

from app.models.lead import Lead
from app.models.lead_score import LeadScore
from app.models.scoring_rule import ScoringRule
from app.repositories.lead_repository import LeadRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.constants import ScoreCategory
from app.core.logging import get_logger

logger = get_logger(__name__)


class LeadScoringService:
    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
    
    def _get_default_rule(self) -> ScoringRule:
        rule = self.db.query(ScoringRule).filter(
            ScoringRule.is_default == True, ScoringRule.is_active == True
        ).first()
        if not rule:
            rule = ScoringRule(
                name="default", description="Default scoring rule",
                problem_severity_weight=20.0, company_size_weight=8.0,
                industry_weight=10.0, country_weight=5.0,
                digital_readiness_weight=15.0, estimated_budget_weight=10.0,
                roi_weight=12.0, data_quality_weight=5.0,
                service_fit_weight=8.0, buying_signals_weight=5.0,
                previous_interaction_weight=2.0,
                hot_threshold=90, warm_threshold=70, medium_threshold=40,
                is_default=True, is_active=True
            )
            self.db.add(rule)
            self.db.commit()
            self.db.refresh(rule)
        return rule
    
    def score_lead(self, lead_id: int, rule_id: Optional[int] = None) -> LeadScore:
        lead = self.lead_repo.get_with_relations(lead_id)
        if not lead:
            raise NotFoundException("Lead", str(lead_id))
        
        rule = self._get_default_rule()
        company = lead.company
        opportunity = lead.opportunity
        
        factors = {
            "problem_severity": self._score_problem_severity(opportunity),
            "company_size": self._score_company_size(company),
            "industry": self._score_industry(company),
            "country": self._score_country(company),
            "digital_readiness": self._score_digital_readiness(company),
            "estimated_budget": self._score_estimated_budget(company),
            "roi": self._score_roi(opportunity),
            "data_quality": self._score_data_quality(company),
            "service_fit": self._score_service_fit(lead),
            "buying_signals": self._score_buying_signals(company),
            "previous_interaction": 20,
        }
        
        weights = rule.get_weights()
        total_score = 0
        factor_details = {}
        
        for factor_name, factor_score in factors.items():
            weight = weights.get(factor_name, 0)
            weighted_score = (factor_score * weight) / 100
            total_score += weighted_score
            factor_details[factor_name] = {
                "score": factor_score, "weight": weight,
                "weighted_score": round(weighted_score, 2)
            }
        
        total_score = int(round(total_score))
        total_score = max(0, min(100, total_score))
        
        score_category = self._get_score_category(total_score, rule)
        
        lead_score = LeadScore(
            lead_id=lead_id, total_score=total_score,
            score_category=score_category,
            problem_severity_score=factors["problem_severity"],
            company_size_score=factors["company_size"],
            industry_score=factors["industry"],
            country_score=factors["country"],
            digital_readiness_score=factors["digital_readiness"],
            estimated_budget_score=factors["estimated_budget"],
            roi_score=factors["roi"],
            data_quality_score=factors["data_quality"],
            service_fit_score=factors["service_fit"],
            buying_signals_score=factors["buying_signals"],
            previous_interaction_score=factors["previous_interaction"],
            weights_used=weights,
            scoring_metadata={"factor_details": factor_details, "rule_id": rule.id},
            scoring_version="1.0"
        )
        
        self.db.add(lead_score)
        lead.total_score = total_score
        lead.score_category = score_category
        
        self.db.commit()
        self.db.refresh(lead_score)
        logger.info(f"Lead {lead.lead_id} scored: {total_score}/100 ({score_category})")
        return lead_score
    
    def _score_problem_severity(self, opportunity) -> int:
        if not opportunity: return 20
        severity_scores = {"critical": 100, "major": 75, "minor": 40, "info": 10}
        return severity_scores.get(opportunity.severity, 20)
    
    def _score_company_size(self, company) -> int:
        score = 50
        data_points = sum([
            bool(company.website), bool(company.phone), bool(company.email),
            bool(company.google_business_url), bool(company.facebook_url),
            bool(company.instagram_url), (company.review_count or 0) >= 50,
        ])
        if data_points >= 6: score = 90
        elif data_points >= 4: score = 70
        elif data_points >= 2: score = 50
        else: score = 30
        if company.rating and company.rating >= 4.0:
            score = min(100, score + 10)
        return score
    
    def _score_industry(self, company) -> int:
        if not company.industry: return 30
        high_priority = ["clinics", "dental_clinics", "restaurants", "salons", "real_estate", "ecommerce"]
        medium_priority = ["car_dealerships", "construction", "training_centers", "retail", "logistics"]
        code = company.industry.code
        if code in high_priority: return 90
        elif code in medium_priority: return 70
        return 50
    
    def _score_country(self, company) -> int:
        if not company.country: return 30
        scores = {"SA": 90, "AE": 85, "QA": 80}
        return scores.get(company.country.code, 50)
    
    def _score_digital_readiness(self, company) -> int:
        has_any = any([company.website, company.phone, company.email,
                      company.facebook_url, company.instagram_url])
        if not has_any: return 20
        if not company.website: return 90
        return 70 if company.website else 40
    
    def _score_estimated_budget(self, company) -> int:
        score = 50
        if company.rating and company.review_count:
            if company.review_count >= 100: score += 20
            elif company.review_count >= 50: score += 10
        if company.industry:
            high_budget = ["real_estate", "clinics", "dental_clinics", "car_dealerships"]
            if company.industry.code in high_budget: score += 20
        return min(100, score)
    
    def _score_roi(self, opportunity) -> int:
        if not opportunity or not opportunity.estimated_roi_percentage: return 40
        roi = opportunity.estimated_roi_percentage
        if roi >= 300: return 100
        elif roi >= 200: return 85
        elif roi >= 100: return 70
        elif roi >= 50: return 50
        return 30
    
    def _score_data_quality(self, company) -> int:
        score = 0
        if company.name: score += 15
        if company.phone: score += 15
        if company.email: score += 15
        if company.website: score += 15
        if company.city: score += 10
        if company.country: score += 10
        if company.industry: score += 10
        if company.rating is not None: score += 5
        if company.review_count: score += 5
        return score
    
    def _score_service_fit(self, lead) -> int:
        if not lead.opportunity or not lead.opportunity.recommended_service_code: return 40
        return 85
    
    def _score_buying_signals(self, company) -> int:
        score = 30
        if company.review_count and company.review_count >= 20: score += 20
        if company.rating and company.rating >= 4.0: score += 20
        return min(100, score)
    
    def _get_score_category(self, total_score: int, rule: ScoringRule) -> str:
        if total_score >= rule.hot_threshold: return ScoreCategory.HOT
        elif total_score >= rule.warm_threshold: return ScoreCategory.WARM
        elif total_score >= rule.medium_threshold: return ScoreCategory.MEDIUM
        return ScoreCategory.LOW
    
    def get_latest_score(self, lead_id: int) -> Optional[LeadScore]:
        return self.db.query(LeadScore).filter(
            LeadScore.lead_id == lead_id
        ).order_by(LeadScore.created_at.desc()).first()
    
    def get_scoring_breakdown(self, lead_id: int) -> Dict[str, Any]:
        latest_score = self.get_latest_score(lead_id)
        if not latest_score:
            raise NotFoundException("LeadScore", f"for lead {lead_id}")
        factors = latest_score.scoring_metadata.get("factor_details", {})
        return {
            "lead_id": lead_id,
            "total_score": latest_score.total_score,
            "score_category": latest_score.score_category,
            "factors": factors,
            "weights_used": latest_score.weights_used,
            "recommendations": self._generate_recommendations(latest_score)
        }
    
    def _generate_recommendations(self, score: LeadScore) -> List[str]:
        recommendations = []
        if score.problem_severity_score < 50:
            recommendations.append("Problem severity is low")
        if score.digital_readiness_score < 50:
            recommendations.append("Low digital readiness")
        if score.data_quality_score < 50:
            recommendations.append("Low data quality")
        if score.total_score >= 90:
            recommendations.append("🔥 HOT lead - prioritize")
        elif score.total_score >= 70:
            recommendations.append("✅ WARM lead")
        return recommendations
