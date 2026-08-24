"""Google Business audit provider"""

from typing import Dict, Any, List, Optional

from app.providers.audit.base_provider import BaseAuditProvider, AuditResult, AuditFindingData
from app.core.logging import get_logger

logger = get_logger(__name__)


class GoogleBusinessAuditProvider(BaseAuditProvider):
    """Provider for Google Business audits"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.name = "google_business_audit"
    
    def validate_config(self) -> bool:
        return True
    
    def audit(
        self, company_data: Dict[str, Any],
        intelligence_data: Optional[Dict[str, Any]] = None
    ) -> AuditResult:
        """Run Google Business audit"""
        findings: List[AuditFindingData] = []
        
        has_google_business = bool(
            company_data.get("google_business_url") or company_data.get("google_place_id")
        )
        rating = company_data.get("rating")
        review_count = company_data.get("review_count", 0)
        
        if not has_google_business:
            findings.append(AuditFindingData(
                category="reviews",
                finding="No Google Business Profile",
                description="Company does not have a Google Business Profile",
                severity="critical",
                confidence="verified",
                business_impact="Won't appear in local searches and Google Maps",
                suggested_solution="Create and verify a Google Business Profile",
                recommended_service_code="google_review_automation",
                implementation_complexity="low",
                estimated_implementation_days=3
            ))
            return AuditResult(
                success=True, provider_name=self.name,
                findings=findings, scores={"reviews": 0},
                overall_score=0, metadata={"has_google_business": False}
            )
        
        # Has Google Business - check details
        findings.extend(self._check_rating(rating))
        findings.extend(self._check_review_count(review_count))
        
        scores = {"reviews": self.calculate_score(findings)}
        
        return AuditResult(
            success=True, provider_name=self.name,
            findings=findings, scores=scores,
            overall_score=self.calculate_score(findings),
            metadata={
                "has_google_business": True,
                "rating": rating,
                "review_count": review_count
            }
        )
    
    def _check_rating(self, rating: Optional[float]) -> List[AuditFindingData]:
        """Check Google rating"""
        findings = []
        if rating is None:
            findings.append(AuditFindingData(
                category="reviews",
                finding="No rating available",
                description="Google Business Profile has no rating yet",
                severity="major",
                confidence="verified",
                business_impact="Without ratings, customers may choose competitors",
                suggested_solution="Encourage customers to leave reviews",
                recommended_service_code="google_review_automation"
            ))
        elif rating < 4.0:
            findings.append(AuditFindingData(
                category="reviews",
                finding=f"Low Google rating: {rating}/5",
                description="Google rating is below 4.0",
                severity="major",
                confidence="verified",
                business_impact="Ratings below 4.0 significantly reduce customer trust",
                suggested_solution="Implement review management strategy",
                recommended_service_code="google_review_automation"
            ))
        return findings
    
    def _check_review_count(self, review_count: int) -> List[AuditFindingData]:
        """Check review count"""
        findings = []
        if review_count < 10:
            findings.append(AuditFindingData(
                category="reviews",
                finding=f"Low review count: {review_count}",
                description="Very few reviews on Google Business Profile",
                severity="major",
                confidence="verified",
                business_impact="Low review count reduces credibility",
                suggested_solution="Implement automated review request system",
                recommended_service_code="google_review_automation"
            ))
        elif review_count < 50:
            findings.append(AuditFindingData(
                category="reviews",
                finding=f"Moderate review count: {review_count}",
                description="Review count could be improved",
                severity="minor",
                confidence="verified",
                business_impact="More reviews increase trust",
                suggested_solution="Continue encouraging reviews"
            ))
        return findings
    
    def get_provider_info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "display_name": "Google Business Profile Audit",
            "description": "Analyzes Google Business Profile presence, ratings, and reviews",
            "categories": ["reviews"],
            "requires_config": False
        }
