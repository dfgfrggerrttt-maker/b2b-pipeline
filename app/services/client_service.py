"""Client service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta
import secrets
import uuid

from app.models.client import Client
from app.models.lead import Lead
from app.models.proposal import Proposal
from app.models.subscription import Subscription
from app.models.invoice import Invoice
from app.models.deliverable import Deliverable
from app.repositories.client_repository import ClientRepository
from app.repositories.lead_repository import LeadRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.security import get_password_hash
from app.core.constants import ClientStatus, ProposalStatus, SubscriptionStatus, InvoiceStatus
from app.core.logging import get_logger

logger = get_logger(__name__)


class ClientService:
    def __init__(self, db: Session):
        self.db = db
        self.client_repo = ClientRepository(db)
        self.lead_repo = LeadRepository(db)
    
    def convert_lead_to_client(
        self, lead_id: int, proposal_id: Optional[int] = None,
        owner_id: Optional[int] = None, portal_password: Optional[str] = None,
        contract_start: Optional[datetime] = None, contract_end: Optional[datetime] = None,
        contract_value: Optional[float] = None, notes: Optional[str] = None,
        create_subscription: bool = True, create_invoice: bool = True
    ) -> Client:
        lead = self.lead_repo.get_with_relations(lead_id)
        if not lead:
            raise NotFoundException("Lead", str(lead_id))
        
        if lead.client:
            raise BadRequestException("Lead already converted to client")
        
        company = lead.company
        
        if not portal_password:
            portal_password = secrets.token_urlsafe(12)
        
        client = Client(
            client_token=self.client_repo.generate_client_token(),
            client_number=self.client_repo.generate_client_number(),
            lead_id=lead.id,
            company_id=company.id if company else None,
            owner_id=owner_id,
            client_name=company.name if company else lead.title,
            contact_name=company.name if company else None,
            contact_email=company.email if company else None,
            contact_phone=company.phone if company else None,
            portal_enabled=True,
            portal_password_hash=get_password_hash(portal_password),
            status=ClientStatus.ACTIVE,
            contract_start=contract_start or datetime.now(timezone.utc),
            contract_end=contract_end,
            contract_value=contract_value or lead.recommended_price,
            notes=notes
        )
        
        self.db.add(client)
        self.db.flush()
        
        # Update lead status
        from app.core.constants import LeadStatus
        lead.status = LeadStatus.WON
        lead.converted_at = datetime.now(timezone.utc)
        
        # Mark proposal as converted
        if proposal_id:
            proposal = self.db.query(Proposal).filter(Proposal.id == proposal_id).first()
            if proposal:
                proposal.status = ProposalStatus.CONVERTED
                proposal.client_id = client.id
        
        # Create subscription
        if create_subscription and lead.matched_service:
            start_date = contract_start or datetime.now(timezone.utc)
            subscription = Subscription(
                subscription_number=f"SUB-{uuid.uuid4().hex[:8].upper()}",
                client_id=client.id,
                service_id=lead.matched_service.id,
                lead_id=lead.id,
                subscription_type="monthly",
                monthly_amount=lead.monthly_price or lead.matched_service.monthly_price or 0,
                currency="USD",
                setup_fee=lead.recommended_price or lead.matched_service.base_price or 0,
                billing_cycle="monthly",
                next_billing_date=start_date + timedelta(days=30),
                start_date=start_date,
                status=SubscriptionStatus.ACTIVE
            )
            self.db.add(subscription)
        
        # Create invoice
        if create_invoice and lead.recommended_price:
            issue_date = contract_start or datetime.now(timezone.utc)
            invoice = Invoice(
                invoice_number=f"INV-{uuid.uuid4().hex[:8].upper()}",
                client_id=client.id,
                invoice_type="setup",
                description="Setup fee",
                subtotal=lead.recommended_price,
                tax_amount=0,
                discount_amount=0,
                total_amount=lead.recommended_price,
                currency="USD",
                issue_date=issue_date,
                due_date=issue_date + timedelta(days=30),
                status=InvoiceStatus.DRAFT
            )
            self.db.add(invoice)
        
        # Create initial deliverables
        now = datetime.now(timezone.utc)
        deliverables_data = [
            {"title": "اجتماع kickoff", "due_days": 3, "type": "milestone"},
            {"title": "تحليل المتطلبات", "due_days": 7, "type": "report"},
            {"title": "تسليم الحل", "due_days": 30, "type": "setup"},
        ]
        for data in deliverables_data:
            deliverable = Deliverable(
                client_id=client.id,
                title=data["title"],
                deliverable_type=data["type"],
                due_date=now + timedelta(days=data["due_days"]),
                status="pending",
                progress_percentage=0
            )
            self.db.add(deliverable)
        
        self.db.commit()
        self.db.refresh(client)
        logger.info(f"Lead {lead.lead_id} converted to client {client.client_number}")
        return client
    
    def create_client(
        self, client_name: str, contact_name: Optional[str] = None,
        contact_email: Optional[str] = None, contact_phone: Optional[str] = None,
        company_id: Optional[int] = None, owner_id: Optional[int] = None,
        portal_password: Optional[str] = None, enable_portal: bool = True,
        contract_start: Optional[datetime] = None, contract_end: Optional[datetime] = None,
        contract_value: Optional[float] = None, notes: Optional[str] = None
    ) -> Client:
        if not portal_password and enable_portal:
            portal_password = secrets.token_urlsafe(12)
        
        client = Client(
            client_token=self.client_repo.generate_client_token(),
            client_number=self.client_repo.generate_client_number(),
            company_id=company_id,
            owner_id=owner_id,
            client_name=client_name,
            contact_name=contact_name,
            contact_email=contact_email,
            contact_phone=contact_phone,
            portal_enabled=enable_portal,
            portal_password_hash=get_password_hash(portal_password) if portal_password else None,
            status=ClientStatus.ACTIVE,
            contract_start=contract_start,
            contract_end=contract_end,
            contract_value=contract_value,
            notes=notes
        )
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client
    
    def get_client(self, client_id: int) -> Client:
        client = self.client_repo.get_with_relations(client_id)
        if not client:
            raise NotFoundException("Client", str(client_id))
        return client
    
    def get_client_by_token(self, client_token: str) -> Client:
        client = self.client_repo.get_by_token(client_token)
        if not client:
            raise NotFoundException("Client", client_token)
        return client
    
    def update_client(self, client_id: int, update_data: Dict[str, Any]) -> Client:
        client = self.get_client(client_id)
        for key, value in update_data.items():
            if hasattr(client, key):
                setattr(client, key, value)
        self.db.commit()
        self.db.refresh(client)
        return client
    
    def list_clients(self, page: int = 1, per_page: int = 20, **filters):
        return self.client_repo.list_clients(page=page, per_page=per_page, **filters)
    
    def get_stats(self) -> Dict[str, Any]:
        return self.client_repo.get_stats()
