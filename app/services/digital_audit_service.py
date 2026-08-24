"""Digital Audit service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime, timezone
import uuid

from app.models.digital_audit import DigitalAudit, AuditFinding
from app.models.company_intelligence import CompanyIntelligence
from app.repositories.company_repository import CompanyRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.logging import get_logger

logger = get_logger(__name__)


class DigitalAuditService:
    def __init__(self, db: Session):
        self.db = db
        self.company_repo = CompanyRepository(db)
    
    def _generate_audit_id(self) -> str:
        return f"AUDIT-{uuid.uuid4().hex[:8].upper()}"
    
    def _generate_finding_id(self) -> str:
        return f"FIND-{uuid.uuid4().hex[:8].upper()}"
    
    def run_audit(
        self, company_id: int, intelligence_id: Optional[int] = None,
        provider_names: Optional[List[str]] = None
    ) -> DigitalAudit:
        company = self.company_repo.get_with_relations(company_id)
        if not company:
            raise NotFoundException("Company", str(company_id))
        
        # Build intelligence if not provided
        if not intelligence_id:
            from app.services.company_intelligence_service import CompanyIntelligenceService
            intelligence_service = CompanyIntelligenceService(self.db)
            intelligence = intelligence_service.build_intelligence(company_id)
            intelligence_id = intelligence.id
        else:
            intelligence = self.db.query(CompanyIntelligence).filter(
                CompanyIntelligence.id == intelligence_id
            ).first()
        
        # Create audit record
        audit = DigitalAudit(
            audit_id=self._generate_audit_id(),
            company_id=company_id,
            intelligence_id=intelligence_id,
            status="running",
            started_at=datetime.now(timezone.utc)
        )
        self.db.add(audit)
        self.db.commit()
        self.db.refresh(audit)
        
        try:
            # Run audit providers
            findings = self._run_audit_providers(company, intelligence)
            
            # Save findings
            severity_counts = {"critical": 0, "major": 0, "minor": 0, "info": 0}
            for finding_data in findings:
                finding = AuditFinding(
                    finding_id=self._generate_finding_id(),
                    audit_id=audit.id,
                    category=finding_data["category"],
                    finding=finding_data["finding"],
                    description=finding_data.get("description"),
                    evidence=finding_data.get("evidence"),
                    severity=finding_data["severity"],
                    confidence=finding_data["confidence"],
                    business_impact=finding_data.get("business_impact"),
                    suggested_solution=finding_data.get("suggested_solution"),
                    recommended_service_code=finding_data.get("recommended_service_code")
                )
                self.db.add(finding)
                severity_counts[finding_data["severity"]] += 1
            
            # Calculate scores
            overall_score = self._calculate_overall_score(findings)
            
            audit.status = "completed"
            audit.completed_at = datetime.now(timezone.utc)
            audit.overall_score = overall_score
            audit.total_findings = len(findings)
            audit.critical_findings = severity_counts["critical"]
            audit.major_findings = severity_counts["major"]
            audit.minor_findings = severity_counts["minor"]
            audit.info_findings = severity_counts["info"]
            
            self.db.commit()
            self.db.refresh(audit)
            logger.info(f"Audit completed for {company.name}: score={overall_score}, findings={len(findings)}")
            return audit
            
        except Exception as e:
            audit.status = "failed"
            audit.completed_at = datetime.now(timezone.utc)
            audit.error_message = str(e)
            self.db.commit()
            logger.error(f"Audit failed: {str(e)}")
            raise
    
    def _run_audit_providers(self, company, intelligence) -> List[Dict[str, Any]]:
        """Run audit providers and return findings"""
        findings = []
        
        # Website audit
        if not company.website:
            findings.append({
                "category": "website",
                "finding": "No website found",
                "description": "Company does not have a website",
                "evidence": "Website field is empty",
                "severity": "critical",
                "confidence": "verified",
                "business_impact": "Missing online presence",
                "suggested_solution": "Create a professional website",
                "recommended_service_code": "business_website"
            })
        else:
            if not company.website.startswith("https://"):
                findings.append({
                    "category": "security",
                    "finding": "Website does not use HTTPS",
                    "severity": "major",
                    "confidence": "verified",
                    "suggested_solution": "Install SSL certificate",
                    "recommended_service_code": "business_website"
                })
        
        # WhatsApp audit
        if not company.whatsapp:
            findings.append({
                "category": "whatsapp",
                "finding": "No WhatsApp contact",
                "severity": "major",
                "confidence": "likely",
                "suggested_solution": "Set up WhatsApp Business",
                "recommended_service_code": "whatsapp_ai_assistant"
            })
        
        # Social media audit
        social_count = sum([
            bool(company.facebook_url), bool(company.instagram_url),
            bool(company.twitter_url), bool(company.linkedin_url),
            bool(company.tiktok_url)
        ])
        if social_count == 0:
            findings.append({
                "category": "social",
                "finding": "No social media presence",
                "severity": "major",
                "confidence": "likely",
                "suggested_solution": "Create social media profiles",
                "recommended_service_code": "ai_marketing_content"
            })
        
        # Google Business audit
        if not company.google_business_url and not company.google_place_id:
            findings.append({
                "category": "reviews",
                "finding": "No Google Business Profile",
                "severity": "critical",
                "confidence": "verified",
                "suggested_solution": "Create Google Business Profile",
                "recommended_service_code": "google_review_automation"
            })
        elif company.rating and company.rating < 4.0:
            findings.append({
                "category": "reviews",
                "finding": f"Low Google rating: {company.rating}/5",
                "severity": "major",
                "confidence": "verified",
                "suggested_solution": "Improve review management"
            })
        
        return findings
    
    def _calculate_overall_score(self, findings: List[Dict[str, Any]]) -> int:
        score = 100
        for finding in findings:
            if finding["severity"] == "critical": score -= 20
            elif finding["severity"] == "major": score -= 10
            elif finding["severity"] == "minor": score -= 3
            elif finding["severity"] == "info": score -= 1
        return max(0, min(100, score))
    
    def get_audit(self, audit_db_id: int) -> DigitalAudit:
        audit = self.db.query(DigitalAudit).filter(DigitalAudit.id == audit_db_id).first()
        if not audit:
            raise NotFoundException("DigitalAudit", str(audit_db_id))
        return audit
    
    def list_audits(
        self, page: int = 1, per_page: int = 20,
        company_id: Optional[int] = None, status: Optional[str] = None
    ) -> Tuple[List[DigitalAudit], int]:
        query = self.db.query(DigitalAudit)
        if company_id:
            query = query.filter(DigitalAudit.company_id == company_id)
        if status:
            query = query.filter(DigitalAudit.status == status)
        total = query.count()
        offset = (page - 1) * per_page
        items = query.order_by(DigitalAudit.created_at.desc()).offset(offset).limit(per_page).all()
        return items, total
