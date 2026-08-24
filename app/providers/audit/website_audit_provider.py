"""Website audit provider"""

from typing import Dict, Any, List, Optional
from urllib.parse import urlparse

from app.providers.audit.base_provider import BaseAuditProvider, AuditResult, AuditFindingData
from app.core.logging import get_logger

logger = get_logger(__name__)


class WebsiteAuditProvider(BaseAuditProvider):
    """Provider for website audits"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.name = "website_audit"
    
    def validate_config(self) -> bool:
        return True
    
    def audit(
        self, company_data: Dict[str, Any],
        intelligence_data: Optional[Dict[str, Any]] = None
    ) -> AuditResult:
        """Run website audit"""
        findings: List[AuditFindingData] = []
        
        website = company_data.get("website")
        
        if not website:
            findings.append(AuditFindingData(
                category="website",
                finding="No website found",
                description="The company does not have a website listed",
                evidence="Website field is empty",
                severity="critical",
                confidence="verified",
                business_impact="Missing online presence reduces credibility and discoverability",
                suggested_solution="Create a professional business website",
                recommended_service_code="business_website",
                implementation_complexity="medium",
                estimated_implementation_days=14
            ))
            return AuditResult(
                success=True, provider_name=self.name,
                findings=findings, scores={"website": 0},
                overall_score=0, metadata={"has_website": False}
            )
        
        # Website exists - run checks
        findings.extend(self._check_https(website))
        findings.extend(self._check_contact_info(company_data))
        findings.extend(self._check_whatsapp(company_data))
        findings.extend(self._check_social_media(company_data))
        
        website_score = self.calculate_score([f for f in findings if f.category == "website"])
        contact_score = self.calculate_score([f for f in findings if f.category == "contact"])
        
        scores = {"website": website_score, "contact": contact_score}
        overall = self.calculate_score(findings)
        
        return AuditResult(
            success=True, provider_name=self.name,
            findings=findings, scores=scores,
            overall_score=overall,
            metadata={"has_website": True, "website_url": website}
        )
    
    def _check_https(self, website: str) -> List[AuditFindingData]:
        """Check if website uses HTTPS"""
        findings = []
        if not website.startswith("https://"):
            findings.append(AuditFindingData(
                category="security",
                finding="Website does not use HTTPS",
                description="The website is not using secure HTTPS protocol",
                evidence=f"Website URL: {website}",
                severity="major",
                confidence="verified",
                business_impact="Non-HTTPS sites are marked as 'Not Secure' by browsers",
                suggested_solution="Install SSL certificate",
                recommended_service_code="business_website",
                implementation_complexity="low",
                estimated_implementation_days=1
            ))
        return findings
    
    def _check_contact_info(self, company_data: Dict[str, Any]) -> List[AuditFindingData]:
        """Check contact information"""
        findings = []
        has_phone = bool(company_data.get("phone"))
        has_email = bool(company_data.get("email"))
        
        if not has_phone and not has_email:
            findings.append(AuditFindingData(
                category="contact",
                finding="No public contact information",
                description="Company has no visible phone or email",
                severity="critical",
                confidence="verified",
                business_impact="Customers cannot contact the business",
                suggested_solution="Add clear contact information",
                recommended_service_code="business_website",
                implementation_complexity="low"
            ))
        return findings
    
    def _check_whatsapp(self, company_data: Dict[str, Any]) -> List[AuditFindingData]:
        """Check WhatsApp presence"""
        findings = []
        if not company_data.get("whatsapp"):
            findings.append(AuditFindingData(
                category="whatsapp",
                finding="No WhatsApp contact available",
                description="Company does not have WhatsApp listed",
                severity="major",
                confidence="likely",
                business_impact="Missing WhatsApp means missing direct customer engagement in GCC",
                suggested_solution="Set up WhatsApp Business",
                recommended_service_code="whatsapp_ai_assistant",
                implementation_complexity="medium",
                estimated_implementation_days=7
            ))
        return findings
    
    def _check_social_media(self, company_data: Dict[str, Any]) -> List[AuditFindingData]:
        """Check social media presence"""
        findings = []
        social_platforms = {
            "facebook_url": "Facebook",
            "instagram_url": "Instagram",
            "twitter_url": "Twitter/X",
            "linkedin_url": "LinkedIn",
            "tiktok_url": "TikTok"
        }
        present_count = sum(1 for key in social_platforms if company_data.get(key))
        
        if present_count == 0:
            findings.append(AuditFindingData(
                category="social",
                finding="No social media presence",
                description="Company has no visible social media profiles",
                severity="major",
                confidence="likely",
                business_impact="Social media is essential for brand visibility",
                suggested_solution="Create profiles on key platforms",
                recommended_service_code="ai_marketing_content",
                implementation_complexity="medium"
            ))
        elif present_count < 2:
            findings.append(AuditFindingData(
                category="social",
                finding="Limited social media presence",
                description=f"Company only has {present_count} social media platform",
                severity="minor",
                confidence="verified",
                business_impact="Limited social presence reduces brand reach",
                suggested_solution="Expand to additional platforms"
            ))
        return findings
    
    def get_provider_info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "display_name": "Website & Digital Presence Audit",
            "description": "Analyzes website, contact info, WhatsApp, and social media",
            "categories": ["website", "contact", "whatsapp", "social", "security"],
            "requires_config": False
        }
