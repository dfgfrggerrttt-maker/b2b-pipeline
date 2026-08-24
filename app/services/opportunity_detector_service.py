"""Opportunity Detector service"""

from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timezone
import uuid

from app.models.opportunity import Opportunity
from app.models.digital_audit import DigitalAudit, AuditFinding
from app.core.exceptions import NotFoundException
from app.core.logging import get_logger

logger = get_logger(__name__)


SERVICE_CATALOG = {
    "business_website": {"name": "Business Website", "base_price": 999},
    "whatsapp_ai_assistant": {"name": "WhatsApp AI Assistant", "base_price": 799},
    "automated_booking": {"name": "Automated Booking", "base_price": 899},
    "google_review_automation": {"name": "Google Review Automation", "base_price": 399},
    "ai_marketing_content": {"name": "AI Marketing Content", "base_price": 499},
    "crm": {"name": "CRM System", "base_price": 1499},
}


class OpportunityDetectorService:
    def __init__(self, db: Session):
        self.db = db
    
    def _generate_opportunity_id(self) -> str:
        return f"OPP-{uuid.uuid4().hex[:8].upper()}"
    
    def detect_opportunities(self, audit_id: int) -> List[Opportunity]:
        audit = self.db.query(DigitalAudit).filter(DigitalAudit.id == audit_id).first()
        if not audit:
            raise NotFoundException("DigitalAudit", str(audit_id))
        
        if not audit.findings:
            return []
        
        opportunities = []
        for finding in audit.findings:
            if finding.severity in ["critical", "major"] and finding.recommended_service_code:
                opp = self._create_opportunity_from_finding(audit.company_id, audit.id, finding)
                opportunities.append(opp)
        
        self._rank_opportunities(opportunities)
        self.db.commit()
        logger.info(f"Detected {len(opportunities)} opportunities from audit {audit.audit_id}")
        return opportunities
    
    def _create_opportunity_from_finding(
        self, company_id: int, audit_id: int, finding: AuditFinding
    ) -> Opportunity:
        service_info = SERVICE_CATALOG.get(finding.recommended_service_code, {})
        
        opportunity = Opportunity(
            opportunity_id=self._generate_opportunity_id(),
            company_id=company_id,
            audit_id=audit_id,
            finding_id=finding.id,
            title=finding.finding,
            problem=finding.description or finding.finding,
            evidence=finding.evidence,
            severity=finding.severity,
            confidence=finding.confidence,
            business_impact=finding.business_impact,
            priority=0,
            recommended_service_code=finding.recommended_service_code,
            recommended_service_name=service_info.get("name"),
            solution_description=finding.suggested_solution,
            estimated_roi_percentage=self._estimate_roi(finding, service_info),
            estimated_monthly_saving=self._estimate_saving(finding),
            estimated_implementation_cost=service_info.get("base_price"),
            status="detected"
        )
        
        self.db.add(opportunity)
        self.db.flush()
        return opportunity
    
    def _estimate_roi(self, finding, service_info) -> float:
        if finding.severity == "critical":
            return 300.0 if finding.category in ["website", "booking"] else 200.0
        elif finding.severity == "major":
            return 100.0
        return 50.0
    
    def _estimate_saving(self, finding) -> float:
        savings_map = {
            "booking": 500.0, "whatsapp": 300.0, "website": 200.0,
            "reviews": 150.0, "social": 200.0
        }
        return savings_map.get(finding.category, 100.0)
    
    def _rank_opportunities(self, opportunities: List[Opportunity]):
        for opp in opportunities:
            priority = 0
            if opp.severity == "critical": priority += 50
            elif opp.severity == "major": priority += 30
            else: priority += 10
            if opp.estimated_roi_percentage:
                priority += min(30, opp.estimated_roi_percentage / 10)
            if opp.confidence == "verified": priority += 20
            elif opp.confidence == "likely": priority += 10
            opp.priority = max(1, min(10, priority // 10))
    
    def get_opportunities_for_company(self, company_id: int, limit: int = 10) -> List[Opportunity]:
        return self.db.query(Opportunity).filter(
            Opportunity.company_id == company_id,
            Opportunity.status.in_(["detected", "qualified"])
        ).order_by(Opportunity.priority.desc()).limit(limit).all()
    
    def list_opportunities(
        self, page: int = 1, per_page: int = 20,
        company_id: Optional[int] = None, status: Optional[str] = None
    ):
        query = self.db.query(Opportunity)
        if company_id:
            query = query.filter(Opportunity.company_id == company_id)
        if status:
            query = query.filter(Opportunity.status == status)
        total = query.count()
        offset = (page - 1) * per_page
        items = query.order_by(Opportunity.priority.desc()).offset(offset).limit(per_page).all()
        return items, total
