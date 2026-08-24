"""Proposal Generator service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta

from app.models.proposal import Proposal
from app.repositories.proposal_repository import ProposalRepository
from app.repositories.lead_repository import LeadRepository
from app.repositories.service_repository import ServiceRepository
from app.core.exceptions import NotFoundException
from app.core.constants import ProposalStatus
from app.core.logging import get_logger

logger = get_logger(__name__)


class ProposalGeneratorService:
    def __init__(self, db: Session):
        self.db = db
        self.proposal_repo = ProposalRepository(db)
        self.lead_repo = LeadRepository(db)
        self.service_repo = ServiceRepository(db)
    
    def generate_proposal(
        self, lead_id: Optional[int] = None, company_id: Optional[int] = None,
        service_id: Optional[int] = None, title: Optional[str] = None,
        executive_summary: Optional[str] = None, problem_statement: Optional[str] = None,
        evidence_section: Optional[str] = None, solution_section: Optional[str] = None,
        features_section: Optional[List[str]] = None, benefits_section: Optional[List[str]] = None,
        implementation_plan: Optional[List[Dict[str, Any]]] = None,
        timeline_section: Optional[str] = None, terms_section: Optional[str] = None,
        setup_price: Optional[float] = None, monthly_price: Optional[float] = None,
        currency: str = "USD", valid_days: int = 30,
        contact_name: Optional[str] = None, contact_email: Optional[str] = None,
        contact_phone: Optional[str] = None, created_by_id: Optional[int] = None,
        auto_generate_pdf: bool = True
    ) -> Proposal:
        lead = None
        company = None
        service = None
        
        if lead_id:
            lead = self.lead_repo.get_with_relations(lead_id)
            if not lead:
                raise NotFoundException("Lead", str(lead_id))
            company = lead.company
        
        if company_id and not company:
            company = self.db.query(__import__('app.models.company', fromlist=['Company']).Company).filter(
                __import__('app.models.company', fromlist=['Company']).Company.id == company_id
            ).first()
            if not company:
                raise NotFoundException("Company", str(company_id))
        
        if service_id:
            service = self.service_repo.get(service_id)
            if not service:
                raise NotFoundException("Service", str(service_id))
        elif lead and lead.matched_service:
            service = lead.matched_service
        
        if lead and lead.opportunity:
            opp = lead.opportunity
            if not problem_statement: problem_statement = opp.problem
            if not evidence_section: evidence_section = opp.evidence
            if not solution_section: solution_section = opp.solution_description
        
        if service:
            if setup_price is None: setup_price = service.base_price
            if monthly_price is None: monthly_price = service.monthly_price
        
        if lead:
            if setup_price is None: setup_price = lead.recommended_price or lead.estimated_price
            if monthly_price is None: monthly_price = lead.monthly_price
        
        valid_until = datetime.now(timezone.utc) + timedelta(days=valid_days)
        
        if not title:
            company_name = company.name if company else "Your Company"
            title = f"عرض تقديم {service.name if service else 'خدماتنا'} - {company_name}"
        
        if not features_section and service:
            features_section = service.get_features_list()[:5]
        
        proposal = Proposal(
            proposal_token=self.proposal_repo.generate_proposal_token(),
            proposal_number=self.proposal_repo.generate_proposal_number(),
            lead_id=lead.id if lead else None,
            company_id=company.id if company else None,
            service_id=service.id if service else None,
            title=title,
            executive_summary=executive_summary,
            problem_statement=problem_statement,
            evidence_section=evidence_section,
            solution_section=solution_section,
            features_section=features_section or [],
            benefits_section=benefits_section or [],
            implementation_plan=implementation_plan or [],
            timeline_section=timeline_section,
            terms_section=terms_section or self._generate_terms(),
            setup_price=setup_price,
            monthly_price=monthly_price,
            currency=currency,
            valid_until=valid_until,
            contact_name=contact_name,
            contact_email=contact_email,
            contact_phone=contact_phone,
            status=ProposalStatus.DRAFT,
            created_by_id=created_by_id,
            proposal_metadata={"auto_generated": True, "generated_at": datetime.now(timezone.utc).isoformat()}
        )
        
        self.db.add(proposal)
        self.db.commit()
        self.db.refresh(proposal)
        logger.info(f"Proposal generated: {proposal.proposal_number}")
        return proposal
    
    def _generate_terms(self) -> str:
        return (
            "شروط العرض:\n"
            "1. هذا العرض صالح لمدة 30 يوماً\n"
            "2. الأسعار شاملة الضريبة\n"
            "3. الدفع 50% عند الموافقة و50% عند التسليم\n"
            "4. يشمل الدعم الفني لمدة 3 أشهر"
        )
    
    def send_proposal(self, proposal_id: int) -> Proposal:
        proposal = self.proposal_repo.get(proposal_id)
        if not proposal:
            raise NotFoundException("Proposal", str(proposal_id))
        proposal.status = ProposalStatus.SENT
        proposal.sent_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(proposal)
        return proposal
    
    def accept_proposal(self, proposal_id: int) -> Proposal:
        proposal = self.proposal_repo.get(proposal_id)
        if not proposal:
            raise NotFoundException("Proposal", str(proposal_id))
        proposal.status = ProposalStatus.ACCEPTED
        proposal.accepted_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(proposal)
        return proposal
    
    def reject_proposal(self, proposal_id: int, reason: Optional[str] = None) -> Proposal:
        proposal = self.proposal_repo.get(proposal_id)
        if not proposal:
            raise NotFoundException("Proposal", str(proposal_id))
        proposal.status = ProposalStatus.REJECTED
        proposal.rejected_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(proposal)
        return proposal
    
    def get_public_proposal(self, proposal_token: str) -> Dict[str, Any]:
        proposal = self.proposal_repo.get_by_token(proposal_token)
        if not proposal:
            raise NotFoundException("Proposal", proposal_token)
        
        self.proposal_repo.record_view(proposal.id)
        
        data = {
            "proposal_number": proposal.proposal_number,
            "title": proposal.title,
            "executive_summary": proposal.executive_summary,
            "problem_statement": proposal.problem_statement,
            "evidence_section": proposal.evidence_section,
            "solution_section": proposal.solution_section,
            "features_section": proposal.features_section or [],
            "benefits_section": proposal.benefits_section or [],
            "implementation_plan": proposal.implementation_plan or [],
            "timeline_section": proposal.timeline_section,
            "terms_section": proposal.terms_section,
            "setup_price": proposal.setup_price,
            "monthly_price": proposal.monthly_price,
            "currency": proposal.currency,
            "valid_until": proposal.valid_until,
            "contact_name": proposal.contact_name,
            "contact_email": proposal.contact_email,
            "contact_phone": proposal.contact_phone,
            "is_expired": proposal.is_expired(),
            "status": proposal.status
        }
        
        if proposal.is_expired() and proposal.status not in ["accepted", "rejected", "converted"]:
            data["status"] = "expired"
        
        return data
    
    def list_proposals(self, page: int = 1, per_page: int = 20, **filters):
        return self.proposal_repo.list_proposals(page=page, per_page=per_page, **filters)
    
    def get_proposal(self, proposal_id: int) -> Proposal:
        proposal = self.proposal_repo.get_with_relations(proposal_id)
        if not proposal:
            raise NotFoundException("Proposal", str(proposal_id))
        return proposal
    
    def get_stats(self) -> Dict[str, Any]:
        return self.proposal_repo.get_stats()
