"""Campaign service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
import uuid

from app.models.campaign import Campaign
from app.models.lead import Lead
from app.services.outreach_service import OutreachService
from app.services.followup_service import FollowupService
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.constants import CampaignStatus, LeadStatus
from app.core.logging import get_logger

logger = get_logger(__name__)


class CampaignService:
    def __init__(self, db: Session):
        self.db = db
        self.outreach_service = OutreachService(db)
        self.followup_service = FollowupService(db)
    
    def create_campaign(
        self, name: str, channel: str, description: Optional[str] = None,
        target_score_categories: Optional[List[str]] = None,
        target_industries: Optional[List[str]] = None,
        target_countries: Optional[List[str]] = None,
        sequence_id: Optional[int] = None,
        daily_send_limit: int = 50, rate_limit_per_hour: int = 10,
        requires_approval: bool = True, owner_id: Optional[int] = None
    ) -> Campaign:
        campaign = Campaign(
            campaign_id=f"CAMP-{uuid.uuid4().hex[:8].upper()}",
            name=name, description=description, channel=channel,
            target_score_categories=target_score_categories or [],
            target_industries=target_industries or [],
            target_countries=target_countries or [],
            sequence_id=sequence_id,
            daily_send_limit=daily_send_limit,
            rate_limit_per_hour=rate_limit_per_hour,
            requires_approval=requires_approval,
            status=CampaignStatus.DRAFT, owner_id=owner_id
        )
        self.db.add(campaign)
        self.db.commit()
        self.db.refresh(campaign)
        logger.info(f"Campaign created: {campaign.campaign_id}")
        return campaign
    
    def activate_campaign(self, campaign_id: int) -> Campaign:
        campaign = self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            raise NotFoundException("Campaign", str(campaign_id))
        if campaign.status != CampaignStatus.DRAFT:
            raise BadRequestException("Only draft campaigns can be activated")
        campaign.status = CampaignStatus.ACTIVE
        campaign.start_date = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(campaign)
        return campaign
    
    def add_leads_to_campaign(
        self, campaign_id: int, lead_ids: Optional[List[int]] = None,
        auto_select: bool = False
    ) -> int:
        campaign = self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            raise NotFoundException("Campaign", str(campaign_id))
        
        if auto_select:
            leads = self.db.query(Lead).filter(
                Lead.is_deleted == False,
                Lead.status.in_([LeadStatus.NEW, LeadStatus.QUALIFIED])
            ).all()
        else:
            if not lead_ids:
                raise BadRequestException("Either lead_ids or auto_select must be provided")
            leads = self.db.query(Lead).filter(Lead.id.in_(lead_ids)).all()
        
        count = 0
        for lead in leads:
            try:
                self.outreach_service.create_message(
                    lead_id=lead.id, channel=campaign.channel,
                    stage="initial", campaign_id=campaign_id,
                    requires_approval=campaign.requires_approval
                )
                self.followup_service.schedule_followups(
                    lead_id=lead.id, sequence_id=campaign.sequence_id,
                    campaign_id=campaign_id, channel=campaign.channel
                )
                campaign.total_leads += 1
                count += 1
                self.db.commit()
            except Exception as e:
                logger.error(f"Failed to add lead {lead.id} to campaign: {str(e)}")
                self.db.rollback()
        
        logger.info(f"Added {count} leads to campaign {campaign.campaign_id}")
        return count
    
    def get_campaign(self, campaign_id: int) -> Campaign:
        campaign = self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            raise NotFoundException("Campaign", str(campaign_id))
        return campaign
    
    def list_campaigns(
        self, page: int = 1, per_page: int = 20, status: Optional[str] = None
    ):
        query = self.db.query(Campaign).filter(Campaign.is_deleted == False)
        if status:
            query = query.filter(Campaign.status == status)
        total = query.count()
        offset = (page - 1) * per_page
        items = query.order_by(Campaign.created_at.desc()).offset(offset).limit(per_page).all()
        return items, total
