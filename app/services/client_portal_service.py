"""Client Portal service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta

from app.models.client import Client
from app.models.deliverable import Deliverable
from app.models.invoice import Invoice
from app.models.subscription import Subscription
from app.models.client_message import ClientMessage
from app.repositories.client_repository import ClientRepository
from app.core.exceptions import NotFoundException, BadRequestException, UnauthorizedException
from app.core.security import verify_password, create_access_token
from app.core.constants import ClientStatus, DeliverableStatus, InvoiceStatus, SubscriptionStatus, MessageDirection
from app.core.logging import get_logger

logger = get_logger(__name__)


class ClientPortalService:
    def __init__(self, db: Session):
        self.db = db
        self.client_repo = ClientRepository(db)
    
    def authenticate_client(self, client_token: str, password: str) -> Dict[str, Any]:
        client = self.client_repo.get_by_token(client_token)
        if not client:
            raise NotFoundException("Client", client_token)
        if not client.portal_enabled:
            raise BadRequestException("Portal access is disabled")
        if client.status != ClientStatus.ACTIVE:
            raise BadRequestException("Client account is not active")
        if not client.portal_password_hash:
            raise BadRequestException("No portal password set")
        if not verify_password(password, client.portal_password_hash):
            raise UnauthorizedException("Invalid credentials")
        
        client.portal_last_login = datetime.now(timezone.utc)
        self.db.commit()
        
        portal_token = create_access_token(
            data={"sub": client.client_token, "client_id": client.id, "type": "portal"},
            expires_delta=timedelta(hours=24)
        )
        
        logger.info(f"Client {client.client_number} logged in to portal")
        return {
            "portal_token": portal_token,
            "expires_in": 24 * 60 * 60,
            "client": {
                "client_number": client.client_number,
                "client_name": client.client_name,
                "contact_name": client.contact_name
            }
        }
    
    def get_portal_info(self, client_id: int) -> Dict[str, Any]:
        client = self.client_repo.get_with_relations(client_id)
        if not client:
            raise NotFoundException("Client", str(client_id))
        
        active_subscriptions = self.db.query(Subscription).filter(
            Subscription.client_id == client_id, Subscription.status == SubscriptionStatus.ACTIVE
        ).all()
        
        recent_invoices = self.db.query(Invoice).filter(
            Invoice.client_id == client_id
        ).order_by(Invoice.created_at.desc()).limit(5).all()
        
        pending_deliverables = self.db.query(Deliverable).filter(
            Deliverable.client_id == client_id,
            Deliverable.status.in_([DeliverableStatus.PENDING, DeliverableStatus.IN_PROGRESS])
        ).order_by(Deliverable.due_date).all()
        
        unread_messages = self.db.query(ClientMessage).filter(
            ClientMessage.client_id == client_id,
            ClientMessage.direction == MessageDirection.OUTBOUND,
            ClientMessage.is_read == False
        ).count()
        
        return {
            "client_number": client.client_number,
            "client_name": client.client_name,
            "contact_name": client.contact_name,
            "status": client.status,
            "contract_start": client.contract_start,
            "contract_end": client.contract_end,
            "active_subscriptions": [
                {"id": sub.id, "subscription_number": sub.subscription_number, "monthly_amount": sub.monthly_amount, "currency": sub.currency, "next_billing_date": sub.next_billing_date, "status": sub.status}
                for sub in active_subscriptions
            ],
            "recent_invoices": [
                {"id": inv.id, "invoice_number": inv.invoice_number, "total_amount": inv.total_amount, "currency": inv.currency, "due_date": inv.due_date, "status": inv.status, "is_overdue": inv.is_overdue()}
                for inv in recent_invoices
            ],
            "pending_deliverables": [
                {"id": del_.id, "title": del_.title, "status": del_.status, "due_date": del_.due_date, "progress_percentage": del_.progress_percentage}
                for del_ in pending_deliverables
            ],
            "unread_messages": unread_messages
        }
    
    def get_deliverables(self, client_id: int) -> List[Deliverable]:
        return self.db.query(Deliverable).filter(Deliverable.client_id == client_id).order_by(Deliverable.due_date).all()
    
    def get_invoices(self, client_id: int) -> List[Invoice]:
        return self.db.query(Invoice).filter(Invoice.client_id == client_id).order_by(Invoice.created_at.desc()).all()
    
    def get_subscriptions(self, client_id: int) -> List[Subscription]:
        return self.db.query(Subscription).filter(Subscription.client_id == client_id).order_by(Subscription.created_at.desc()).all()
    
    def get_messages(self, client_id: int, page: int = 1, per_page: int = 20) -> List[ClientMessage]:
        offset = (page - 1) * per_page
        return self.db.query(ClientMessage).filter(
            ClientMessage.client_id == client_id
        ).order_by(ClientMessage.created_at.desc()).offset(offset).limit(per_page).all()
    
    def create_message(
        self, client_id: int, body: str, subject: Optional[str] = None,
        category: str = "general", priority: str = "normal",
        direction: str = MessageDirection.INBOUND, sent_by_id: Optional[int] = None
    ) -> ClientMessage:
        message = ClientMessage(
            client_id=client_id, sent_by_id=sent_by_id,
            direction=direction, subject=subject, body=body,
            category=category, priority=priority,
            is_read=(direction == MessageDirection.OUTBOUND)
        )
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        logger.info(f"Message created for client {client_id}")
        return message
    
    def mark_message_read(self, message_id: int) -> ClientMessage:
        message = self.db.query(ClientMessage).filter(ClientMessage.id == message_id).first()
        if not message:
            raise NotFoundException("ClientMessage", str(message_id))
        message.is_read = True
        message.read_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(message)
        return message
