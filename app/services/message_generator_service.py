"""Message Generator service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List

from app.models.message_template import MessageTemplate
from app.models.lead import Lead
from app.models.company import Company
from app.repositories.lead_repository import LeadRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.logging import get_logger

logger = get_logger(__name__)


class MessageGeneratorService:
    """Message Generator business logic"""
    
    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
    
    def generate_message(
        self, lead_id: int, channel: str, stage: str = "initial",
        template_id: Optional[int] = None, template_code: Optional[str] = None,
        custom_variables: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate a personalized message for a lead"""
        lead = self.lead_repo.get_with_relations(lead_id)
        if not lead:
            raise NotFoundException("Lead", str(lead_id))
        
        company = lead.company
        if not company:
            raise BadRequestException("Lead has no associated company")
        
        # Get template
        template = self._get_template(channel, stage, template_id, template_code, company)
        if not template:
            # Create default template if none exists
            template = self._create_default_template(channel, stage)
        
        # Get personalization data
        personalization_data = self._build_personalization_data(lead, company, custom_variables)
        
        # Validate template
        self._validate_template(template.body, lead, company)
        
        # Generate content
        subject = self._apply_template(template.subject, personalization_data) if template.subject else None
        body = self._apply_template(template.body, personalization_data)
        
        # Validate final message
        self._validate_final_message(body, lead, company)
        
        # Update template usage
        template.usage_count = (template.usage_count or 0) + 1
        self.db.commit()
        
        return {
            "template_id": template.id,
            "template_code": template.code,
            "channel": channel,
            "stage": stage,
            "subject": subject,
            "body": body,
            "recipient_name": company.name,
            "recipient_contact": self._get_recipient_contact(company, channel),
            "personalization_data": personalization_data
        }
    
    def _get_template(self, channel, stage, template_id, template_code, company):
        """Get appropriate template"""
        if template_id:
            return self.db.query(MessageTemplate).filter(
                MessageTemplate.id == template_id,
                MessageTemplate.is_active == True,
                MessageTemplate.is_deleted == False
            ).first()
        
        if template_code:
            return self.db.query(MessageTemplate).filter(
                MessageTemplate.code == template_code,
                MessageTemplate.is_active == True,
                MessageTemplate.is_deleted == False
            ).first()
        
        query = self.db.query(MessageTemplate).filter(
            MessageTemplate.channel == channel,
            MessageTemplate.stage == stage,
            MessageTemplate.is_active == True,
            MessageTemplate.is_deleted == False
        )
        
        templates = query.order_by(MessageTemplate.priority.desc()).all()
        
        if company.industry:
            for template in templates:
                target_industries = template.target_industries or []
                if company.industry.code in target_industries:
                    return template
        
        return templates[0] if templates else None
    
    def _create_default_template(self, channel: str, stage: str) -> MessageTemplate:
        """Create a default template"""
        import uuid
        
        templates = {
            ("email", "initial"): {
                "subject": "فرصة لتحسين {{company_name}}",
                "body": "مرحباً {{company_name}}،\n\nلاحظنا {{opportunity_problem}}.\n\n{{opportunity_solution}}\n\nنتطلع للتواصل معكم.\n\nمع أطيب التحيات"
            },
            ("whatsapp", "initial"): {
                "subject": None,
                "body": "مرحباً {{company_name}}، لاحظنا {{opportunity_problem}}. هل يمكننا مساعدتكم؟"
            },
            ("email", "followup_1"): {
                "subject": "متابعة: عرضنا لـ {{company_name}}",
                "body": "مرحباً،\n\nنتابع معكم بخصوص عرضنا السابق.\n\nهل لديكم أي استفسارات؟"
            },
        }
        
        key = (channel, stage)
        default = templates.get(key, templates[("email", "initial")])
        
        template = MessageTemplate(
            code=f"default_{channel}_{stage}_{uuid.uuid4().hex[:6]}",
            name=f"Default {channel} {stage}",
            channel=channel, stage=stage,
            subject=default["subject"],
            body=default["body"],
            is_active=True, is_system=True, priority=0
        )
        self.db.add(template)
        self.db.commit()
        self.db.refresh(template)
        return template
    
    def _validate_template(self, template_body: str, lead: Lead, company: Company):
        """Validate template contains necessary placeholders"""
        if not template_body:
            return
        if lead.opportunity and "{{opportunity_problem}}" not in template_body:
            logger.warning("Template does not reference opportunity problem")
    
    def _validate_final_message(self, body: str, lead: Lead, company: Company):
        """Validate final message content"""
        if not body:
            return
        problematic_phrases = [
            "نظامكم سيئ", "موقعكم سيء",
            "your system is bad", "your website is terrible"
        ]
        body_lower = body.lower()
        for phrase in problematic_phrases:
            if phrase.lower() in body_lower:
                raise BadRequestException(f"Message contains inappropriate language: '{phrase}'")
    
    def _build_personalization_data(
        self, lead: Lead, company: Company, custom_variables: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Build personalization data"""
        data = {
            "company_name": company.name,
            "company_city": company.city,
            "company_country": company.country.name_en if company.country else "",
            "company_industry": company.industry.name_en if company.industry else "",
            "company_website": company.website or "",
            "company_phone": company.phone or "",
            "company_rating": company.rating or 0,
            "company_review_count": company.review_count or 0,
            "lead_title": lead.title,
            "lead_description": lead.description or "",
            "lead_score": lead.total_score,
            "lead_score_category": lead.score_category or "MEDIUM",
            "opportunity_problem": "",
            "opportunity_evidence": "",
            "opportunity_impact": "",
            "opportunity_solution": "",
            "demo_link": "",
            "demo_token": "",
            "roi_percentage": 0,
            "estimated_saving": 0,
            "estimated_revenue_increase": 0,
            "recommended_price": lead.recommended_price or 0,
            "monthly_price": lead.monthly_price or 0,
            "currency": "USD",
            "service_name": lead.matched_service_name or "",
            "service_code": lead.matched_service_code or "",
        }
        
        if lead.opportunity:
            opp = lead.opportunity
            data["opportunity_problem"] = opp.problem or ""
            data["opportunity_evidence"] = opp.evidence or ""
            data["opportunity_impact"] = opp.business_impact or ""
            data["opportunity_solution"] = opp.solution_description or ""
            if opp.estimated_roi_percentage:
                data["roi_percentage"] = round(opp.estimated_roi_percentage, 1)
            if opp.estimated_monthly_saving:
                data["estimated_saving"] = round(opp.estimated_monthly_saving, 2)
            if opp.estimated_monthly_revenue_increase:
                data["estimated_revenue_increase"] = round(opp.estimated_monthly_revenue_increase, 2)
        
        # Add demo link
        if lead.demos:
            sorted_demos = sorted(lead.demos, key=lambda d: d.created_at, reverse=True)
            for demo in sorted_demos:
                if demo.is_accessible():
                    data["demo_link"] = f"/demos/view/{demo.demo_token}"
                    data["demo_token"] = demo.demo_token
                    break
        
        if custom_variables:
            data.update(custom_variables)
        
        return data
    
    def _apply_template(self, template: str, data: Dict[str, Any]) -> str:
        """Apply personalization data to template"""
        if not template:
            return ""
        result = template
        for key, value in data.items():
            placeholder = "{{" + key + "}}"
            if placeholder in result:
                result = result.replace(placeholder, str(value))
        return result
    
    def _get_recipient_contact(self, company: Company, channel: str) -> str:
        """Get appropriate recipient contact for channel"""
        if channel == "email":
            return company.email or ""
        elif channel in ["whatsapp", "sms"]:
            return company.whatsapp or company.phone or ""
        return company.phone or company.email or ""
    
    def list_templates(
        self, channel: Optional[str] = None, stage: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[MessageTemplate]:
        """List message templates"""
        query = self.db.query(MessageTemplate).filter(MessageTemplate.is_deleted == False)
        if channel:
            query = query.filter(MessageTemplate.channel == channel)
        if stage:
            query = query.filter(MessageTemplate.stage == stage)
        if is_active is not None:
            query = query.filter(MessageTemplate.is_active == is_active)
        return query.order_by(MessageTemplate.priority.desc(), MessageTemplate.name).all()
    
    def create_template(self, data: Dict[str, Any]) -> MessageTemplate:
        """Create a new message template"""
        template = MessageTemplate(**data)
        self.db.add(template)
        self.db.commit()
        self.db.refresh(template)
        return template
    
    def update_template(self, template_id: int, data: Dict[str, Any]) -> MessageTemplate:
        """Update a message template"""
        template = self.db.query(MessageTemplate).filter(MessageTemplate.id == template_id).first()
        if not template:
            raise NotFoundException("MessageTemplate", str(template_id))
        if template.is_system:
            raise BadRequestException("Cannot modify system template")
        for key, value in data.items():
            if hasattr(template, key):
                setattr(template, key, value)
        self.db.commit()
        self.db.refresh(template)
        return template
