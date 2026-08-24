"""Follow-up service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta

from app.models.followup import Followup
from app.models.lead import Lead
from app.models.outreach_sequence import OutreachSequence
from app.models.message import Message
from app.services.outreach_service import OutreachService
from app.core.exceptions import NotFoundException
from app.core.constants import FollowupStatus, MessageStage, LeadStatus, MessageStatus
from app.core.logging import get_logger

logger = get_logger(__name__)


DEFAULT_SEQUENCE_STEPS = [
    {"day": 0, "stage": MessageStage.INITIAL},
    {"day": 2, "stage": MessageStage.FOLLOWUP_1},
    {"day": 5, "stage": MessageStage.VALUE_MESSAGE},
    {"day": 9, "stage": MessageStage.FINAL},
]


class FollowupService:
    def __init__(self, db: Session):
        self.db = db
        self.outreach_service = OutreachService(db)
    
    def schedule_followups(
        self, lead_id: int, sequence_id: Optional[int] = None,
        campaign_id: Optional[int] = None, channel: str = "email",
        start_date: Optional[datetime] = None
    ) -> List[Followup]:
        lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            raise NotFoundException("Lead", str(lead_id))
        
        if sequence_id:
            sequence = self.db.query(OutreachSequence).filter(OutreachSequence.id == sequence_id).first()
            if not sequence:
                raise NotFoundException("OutreachSequence", str(sequence_id))
            steps = sequence.steps
        else:
            steps = DEFAULT_SEQUENCE_STEPS
        
        if not start_date:
            start_date = datetime.now(timezone.utc)
        
        followups = []
        for idx, step in enumerate(steps, start=1):
            scheduled_at = start_date + timedelta(days=step["day"])
            followup = Followup(
                lead_id=lead_id, campaign_id=campaign_id,
                sequence_id=sequence_id, step_number=idx,
                stage=step["stage"], channel=channel,
                scheduled_at=scheduled_at, status=FollowupStatus.SCHEDULED
            )
            self.db.add(followup)
            followups.append(followup)
        
        self.db.commit()
        for fu in followups:
            self.db.refresh(fu)
        
        logger.info(f"Scheduled {len(followups)} follow-ups for lead {lead.lead_id}")
        return followups
    
    def process_due_followups(self) -> List[Message]:
        now = datetime.now(timezone.utc)
        due_followups = self.db.query(Followup).filter(
            Followup.status == FollowupStatus.SCHEDULED,
            Followup.scheduled_at <= now
        ).all()
        
        messages = []
        for followup in due_followups:
            if self._should_skip_followup(followup):
                followup.status = FollowupStatus.SKIPPED
                followup.skip_reason = self._get_skip_reason(followup)
                continue
            
            try:
                message = self.outreach_service.create_message(
                    lead_id=followup.lead_id, channel=followup.channel,
                    stage=followup.stage, campaign_id=followup.campaign_id
                )
                followup.message_id = message.id
                followup.status = FollowupStatus.SENT
                followup.sent_at = now
                messages.append(message)
            except Exception as e:
                logger.error(f"Failed to process followup {followup.id}: {str(e)}")
                followup.status = FollowupStatus.SKIPPED
                followup.skip_reason = f"Error: {str(e)}"
        
        self.db.commit()
        logger.info(f"Processed {len(due_followups)} due follow-ups")
        return messages
    
    def _should_skip_followup(self, followup: Followup) -> bool:
        lead = followup.lead
        if not lead:
            return True
        if lead.status in [LeadStatus.REPLIED, LeadStatus.INTERESTED, LeadStatus.DEMO_VIEWED, LeadStatus.MEETING, LeadStatus.PROPOSAL, LeadStatus.NEGOTIATION, LeadStatus.WON]:
            return True
        if lead.status == LeadStatus.LOST:
            return True
        replied_messages = self.db.query(Message).filter(
            Message.lead_id == lead.id, Message.status == MessageStatus.REPLIED
        ).count()
        if replied_messages > 0:
            return True
        return False
    
    def _get_skip_reason(self, followup: Followup) -> str:
        lead = followup.lead
        if not lead:
            return "Lead not found"
        if lead.status == LeadStatus.WON:
            return "Lead won"
        elif lead.status == LeadStatus.LOST:
            return "Lead lost"
        elif lead.status in [LeadStatus.REPLIED, LeadStatus.INTERESTED]:
            return "Lead replied"
        return "Stop condition met"
    
    def skip_followup(self, followup_id: int, reason: str) -> Followup:
        followup = self.db.query(Followup).filter(Followup.id == followup_id).first()
        if not followup:
            raise NotFoundException("Followup", str(followup_id))
        followup.status = FollowupStatus.SKIPPED
        followup.skip_reason = reason
        self.db.commit()
        self.db.refresh(followup)
        return followup
    
    def list_followups(
        self, lead_id: Optional[int] = None, status: Optional[str] = None,
        page: int = 1, per_page: int = 20
    ):
        query = self.db.query(Followup)
        if lead_id:
            query = query.filter(Followup.lead_id == lead_id)
        if status:
            query = query.filter(Followup.status == status)
        total = query.count()
        offset = (page - 1) * per_page
        items = query.order_by(Followup.scheduled_at).offset(offset).limit(per_page).all()
        return items, total
