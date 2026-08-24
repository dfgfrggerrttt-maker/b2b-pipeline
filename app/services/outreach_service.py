"""Outreach service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List, Union
from datetime import datetime, timezone
import uuid

from app.models.message import Message
from app.models.lead import Lead
from app.services.compliance_service import ComplianceService
from app.services.message_generator_service import MessageGeneratorService
from app.providers.registry import ProviderRegistry
from app.providers.email.base_provider import BaseEmailProvider
from app.providers.whatsapp.base_provider import BaseWhatsAppProvider
from app.providers.sms.base_provider import BaseSMSProvider
from app.repositories.lead_repository import LeadRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.constants import MessageStatus, ApprovalStatus, MessageChannel, LeadStatus
from app.core.logging import get_logger

logger = get_logger(__name__)


class OutreachService:
    """Outreach business logic"""
    
    def __init__(self, db: Session):
        self.db = db
        self.compliance_service = ComplianceService(db)
        self.message_generator = MessageGeneratorService(db)
        self.lead_repo = LeadRepository(db)
    
    def create_message(
        self, lead_id: int, channel: str, stage: str = "initial",
        template_id: Optional[int] = None, template_code: Optional[str] = None,
        campaign_id: Optional[int] = None, requires_approval: bool = True,
        scheduled_at: Optional[datetime] = None, created_by_id: Optional[int] = None
    ) -> Message:
        """Create a new message"""
        lead = self.lead_repo.get_with_relations(lead_id)
        if not lead:
            raise NotFoundException("Lead", str(lead_id))
        
        company = lead.company
        if not company:
            raise BadRequestException("Lead has no associated company")
        
        # Generate message content
        generated = self.message_generator.generate_message(
            lead_id=lead_id, channel=channel, stage=stage,
            template_id=template_id, template_code=template_code
        )
        
        # Check compliance
        recipient_contact = generated["recipient_contact"]
        if not recipient_contact:
            raise BadRequestException(f"No contact information for {channel}")
        
        compliance = self.compliance_service.check_compliance(
            contact_value=recipient_contact, channel=channel, company_id=company.id
        )
        
        if not compliance["is_allowed"]:
            raise BadRequestException(f"Cannot send message: {'; '.join(compliance['reasons'])}")
        
        message = Message(
            message_id=f"MSG-{uuid.uuid4().hex[:8].upper()}",
            lead_id=lead_id, company_id=company.id,
            campaign_id=campaign_id, template_id=generated["template_id"],
            channel=channel, stage=stage,
            subject=generated.get("subject"), body=generated["body"],
            recipient_name=generated["recipient_name"],
            recipient_contact=recipient_contact, recipient_type="company",
            status=MessageStatus.PENDING_APPROVAL if requires_approval else MessageStatus.APPROVED,
            approval_status=ApprovalStatus.PENDING if requires_approval else ApprovalStatus.APPROVED,
            scheduled_at=scheduled_at,
            personalization_data=generated["personalization_data"]
        )
        
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        logger.info(f"Message created: {message.message_id} for lead {lead.lead_id}")
        return message
    
    def approve_message(
        self, message_id: int, approved_by_id: int,
        approved: bool, rejection_reason: Optional[str] = None
    ) -> Message:
        """Approve or reject a message"""
        message = self.db.query(Message).filter(Message.id == message_id).first()
        if not message:
            raise NotFoundException("Message", str(message_id))
        
        if message.approval_status != ApprovalStatus.PENDING:
            raise BadRequestException("Message already processed")
        
        message.approved_by_id = approved_by_id
        message.approved_at = datetime.now(timezone.utc)
        
        if approved:
            message.approval_status = ApprovalStatus.APPROVED
            message.status = MessageStatus.APPROVED
        else:
            message.approval_status = ApprovalStatus.REJECTED
            message.status = MessageStatus.REJECTED
            message.rejection_reason = rejection_reason
        
        self.db.commit()
        self.db.refresh(message)
        return message
    
    def send_message(self, message_id: int, provider_name: Optional[str] = None) -> Message:
        """Send an approved message"""
        message = self.db.query(Message).filter(Message.id == message_id).first()
        if not message:
            raise NotFoundException("Message", str(message_id))
        
        if message.status != MessageStatus.APPROVED:
            raise BadRequestException("Message must be approved before sending")
        
        provider = self._get_provider(message.channel, provider_name)
        if not provider:
            raise BadRequestException(f"No provider available for {message.channel}")
        
        try:
            result = self._send_via_provider(provider, message)
            
            if result.success:
                message.status = MessageStatus.SENT
                message.sent_at = datetime.now(timezone.utc)
                message.provider_used = provider.name
                message.provider_message_id = result.provider_message_id
                message.provider_response = result.response_data
                
                if message.lead:
                    if message.lead.status == LeadStatus.NEW:
                        message.lead.status = LeadStatus.CONTACTED
                        message.lead.last_contacted_at = datetime.now(timezone.utc)
            else:
                message.status = MessageStatus.FAILED
                message.error_message = result.error
                message.retry_count = (message.retry_count or 0) + 1
            
        except Exception as e:
            message.status = MessageStatus.FAILED
            message.error_message = str(e)
            message.retry_count = (message.retry_count or 0) + 1
        
        self.db.commit()
        self.db.refresh(message)
        return message
    
    def _get_provider(self, channel: str, provider_name: Optional[str] = None):
        """Get appropriate provider for channel"""
        if channel == MessageChannel.EMAIL:
            return ProviderRegistry.get_email_provider(provider_name or "mock_email")
        elif channel == MessageChannel.WHATSAPP:
            return ProviderRegistry.get_whatsapp_provider(provider_name or "mock_whatsapp")
        elif channel == MessageChannel.SMS:
            return ProviderRegistry.get_sms_provider(provider_name or "mock_sms")
        return None
    
    def _send_via_provider(
        self, provider: Union[BaseEmailProvider, BaseWhatsAppProvider, BaseSMSProvider],
        message: Message
    ):
        """Send message via provider"""
        if message.channel == MessageChannel.EMAIL:
            return provider.send_email(
                to_email=message.recipient_contact,
                subject=message.subject or "",
                body=message.body,
                from_name="B2B Pipeline"
            )
        elif message.channel == MessageChannel.WHATSAPP:
            return provider.send_message(
                phone_number=message.recipient_contact,
                message=message.body
            )
        elif message.channel == MessageChannel.SMS:
            return provider.send_sms(
                phone_number=message.recipient_contact,
                message=message.body
            )
        raise BadRequestException(f"Unsupported channel: {message.channel}")
    
    def list_messages(
        self, page: int = 1, per_page: int = 20,
        lead_id: Optional[int] = None, campaign_id: Optional[int] = None,
        status: Optional[str] = None, channel: Optional[str] = None
    ):
        """List messages with filters"""
        query = self.db.query(Message)
        if lead_id:
            query = query.filter(Message.lead_id == lead_id)
        if campaign_id:
            query = query.filter(Message.campaign_id == campaign_id)
        if status:
            query = query.filter(Message.status == status)
        if channel:
            query = query.filter(Message.channel == channel)
        total = query.count()
        offset = (page - 1) * per_page
        items = query.order_by(Message.created_at.desc()).offset(offset).limit(per_page).all()
        return items, total
    
    def get_message(self, message_id: int) -> Message:
        """Get message by ID"""
        message = self.db.query(Message).filter(Message.id == message_id).first()
        if not message:
            raise NotFoundException("Message", str(message_id))
        return message
