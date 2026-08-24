"""Lead service"""

from sqlalchemy.orm import Session
from typing import Optional, List, Tuple, Dict, Any
from datetime import datetime, timezone

from app.models.lead import Lead
from app.models.opportunity import Opportunity
from app.repositories.lead_repository import LeadRepository
from app.repositories.company_repository import CompanyRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.constants import LeadStatus
from app.core.logging import get_logger

logger = get_logger(__name__)


class LeadService:
    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.company_repo = CompanyRepository(db)
    
    def get_lead(self, lead_id: int) -> Lead:
        lead = self.lead_repo.get_with_relations(lead_id)
        if not lead:
            raise NotFoundException("Lead", str(lead_id))
        return lead
    
    def create_lead(
        self, company_id: int, title: str,
        opportunity_id: Optional[int] = None, audit_id: Optional[int] = None,
        description: Optional[str] = None, owner_id: Optional[int] = None
    ) -> Lead:
        company = self.company_repo.get(company_id)
        if not company:
            raise NotFoundException("Company", str(company_id))
        
        lead = Lead(
            lead_id=self.lead_repo.generate_lead_id(),
            company_id=company_id,
            opportunity_id=opportunity_id,
            audit_id=audit_id,
            title=title,
            description=description,
            owner_id=owner_id,
            status=LeadStatus.NEW
        )
        self.db.add(lead)
        self.db.commit()
        self.db.refresh(lead)
        logger.info(f"Lead created: {lead.lead_id} for company {company.name}")
        return lead
    
    def create_leads_from_opportunities(self, company_id: int) -> List[Lead]:
        opportunities = self.db.query(Opportunity).filter(
            Opportunity.company_id == company_id,
            Opportunity.status.in_(['detected', 'qualified']),
            ~Opportunity.id.in_(
                self.db.query(Lead.opportunity_id).filter(Lead.opportunity_id.isnot(None))
            )
        ).all()
        
        created = []
        for opp in opportunities:
            lead = self.create_lead(
                company_id=company_id,
                title=opp.title,
                opportunity_id=opp.id,
                description=opp.problem
            )
            created.append(lead)
        return created
    
    def update_lead(self, lead_id: int, update_data: Dict[str, Any]) -> Lead:
        lead = self.get_lead(lead_id)
        if "status" in update_data:
            new_status = update_data["status"]
            old_status = lead.status
            self._validate_status_transition(old_status, new_status)
            if new_status == LeadStatus.WON and old_status != LeadStatus.WON:
                lead.converted_at = datetime.now(timezone.utc)
            elif new_status == LeadStatus.LOST and old_status != LeadStatus.LOST:
                lead.lost_at = datetime.now(timezone.utc)
            lead.status = new_status
        
        updatable = ["title", "description", "owner_id", "notes", "lost_reason", "next_followup_at"]
        for field in updatable:
            if field in update_data:
                setattr(lead, field, update_data[field])
        
        self.db.commit()
        self.db.refresh(lead)
        return lead
    
    def _validate_status_transition(self, old_status: str, new_status: str):
        valid_transitions = {
            LeadStatus.NEW: [LeadStatus.AUDITED, LeadStatus.QUALIFIED, LeadStatus.CONTACTED, LeadStatus.LOST],
            LeadStatus.AUDITED: [LeadStatus.QUALIFIED, LeadStatus.CONTACTED, LeadStatus.LOST],
            LeadStatus.QUALIFIED: [LeadStatus.CONTACTED, LeadStatus.LOST],
            LeadStatus.CONTACTED: [LeadStatus.REPLIED, LeadStatus.LOST],
            LeadStatus.REPLIED: [LeadStatus.INTERESTED, LeadStatus.LOST],
            LeadStatus.INTERESTED: [LeadStatus.DEMO_VIEWED, LeadStatus.MEETING, LeadStatus.LOST],
            LeadStatus.DEMO_VIEWED: [LeadStatus.MEETING, LeadStatus.LOST],
            LeadStatus.MEETING: [LeadStatus.PROPOSAL, LeadStatus.LOST],
            LeadStatus.PROPOSAL: [LeadStatus.NEGOTIATION, LeadStatus.WON, LeadStatus.LOST],
            LeadStatus.NEGOTIATION: [LeadStatus.WON, LeadStatus.LOST],
            LeadStatus.WON: [LeadStatus.LOST],
            LeadStatus.LOST: [LeadStatus.NEW],
        }
        allowed = valid_transitions.get(old_status, [])
        if new_status not in allowed:
            raise BadRequestException(f"Invalid transition: {old_status} → {new_status}")
    
    def list_leads(self, page: int = 1, per_page: int = 20, **filters) -> Tuple[List[Lead], int]:
        return self.lead_repo.list_leads(page=page, per_page=per_page, **filters)
    
    def get_leads_for_company(self, company_id: int) -> List[Lead]:
        return self.lead_repo.get_by_company(company_id)
    
    def delete_lead(self, lead_id: int, soft: bool = True) -> bool:
        return self.lead_repo.delete(lead_id, soft=soft)
    
    def get_stats(self) -> Dict[str, Any]:
        return self.lead_repo.get_stats()
