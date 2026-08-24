"""Demo Generator service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta

from app.models.demo import Demo
from app.models.lead import Lead
from app.models.company import Company
from app.models.service import Service
from app.repositories.demo_repository import DemoRepository
from app.repositories.lead_repository import LeadRepository
from app.repositories.service_repository import ServiceRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.constants import DemoTemplateType, ProposalStatus
from app.core.logging import get_logger

logger = get_logger(__name__)


DEMO_DATA_TEMPLATES = {
    "booking": {
        "sample_appointments": [
            {"customer": "أحمد محمد", "service": "استشارة عامة", "time": "10:00 AM", "status": "confirmed"},
            {"customer": "فاطمة علي", "service": "متابعة", "time": "11:30 AM", "status": "confirmed"},
        ],
        "sample_services": [
            {"name": "استشارة عامة", "price": 150, "duration": "30 min"},
            {"name": "فحص شامل", "price": 300, "duration": "60 min"},
        ],
    },
    "website": {
        "sample_pages": ["الرئيسية", "خدماتنا", "من نحن", "اتصل بنا"],
        "sample_features": ["تصميم متجاوب", "سرعة عالية", "SEO محسّن"],
    },
    "whatsapp": {
        "sample_messages": [
            {"from": "customer", "text": "مرحبا، أريد حجز موعد", "time": "10:00 AM"},
            {"from": "bot", "text": "أهلا! متى تفضل الحضور؟", "time": "10:00 AM"},
        ],
    },
}


class DemoGeneratorService:
    def __init__(self, db: Session):
        self.db = db
        self.demo_repo = DemoRepository(db)
        self.lead_repo = LeadRepository(db)
        self.service_repo = ServiceRepository(db)
    
    def generate_demo(
        self, lead_id: Optional[int] = None, company_id: Optional[int] = None,
        service_id: Optional[int] = None, title: Optional[str] = None,
        description: Optional[str] = None, template_type: str = DemoTemplateType.GENERIC,
        expires_in_days: int = 30, created_by_id: Optional[int] = None,
        auto_generate_pdf: bool = True
    ) -> Demo:
        lead = None
        company = None
        service = None
        
        if lead_id:
            lead = self.lead_repo.get_with_relations(lead_id)
            if not lead:
                raise NotFoundException("Lead", str(lead_id))
            company = lead.company
        
        if company_id and not company:
            company = self.db.query(Company).filter(Company.id == company_id).first()
            if not company:
                raise NotFoundException("Company", str(company_id))
        
        if service_id:
            service = self.service_repo.get(service_id)
            if not service:
                raise NotFoundException("Service", str(service_id))
        elif lead and lead.matched_service:
            service = lead.matched_service
        
        if template_type == DemoTemplateType.GENERIC and service:
            template_type = self._infer_template_type(service.code)
        
        demo_token = self.demo_repo.generate_demo_token()
        expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days)
        demo_data = DEMO_DATA_TEMPLATES.get(template_type, {})
        
        solution_description = None
        key_features = []
        benefits = []
        
        if service:
            solution_description = service.description
            key_features = service.get_features_list()[:5]
            benefits = self._generate_benefits(service.code, company)
        
        estimated_price = None
        monthly_price = None
        if lead:
            estimated_price = lead.recommended_price or lead.estimated_price
            monthly_price = lead.monthly_price
        elif service:
            estimated_price = service.base_price
            monthly_price = service.monthly_price
        
        if not title:
            title = self._generate_title(company, service)
        
        demo = Demo(
            demo_token=demo_token,
            lead_id=lead.id if lead else None,
            company_id=company.id if company else None,
            service_id=service.id if service else None,
            title=title,
            description=description or self._generate_description(service, template_type),
            template_type=template_type,
            company_name=company.name if company else "Demo Company",
            company_industry=company.industry.name_en if company and company.industry else None,
            company_city=company.city if company else None,
            company_country=company.country.name_en if company and company.country else None,
            recommended_service_code=service.code if service else None,
            recommended_service_name=service.name if service else None,
            solution_description=solution_description,
            key_features=key_features,
            benefits=benefits,
            estimated_price=estimated_price,
            monthly_price=monthly_price,
            currency=service.currency if service else "USD",
            is_active=True,
            expires_at=expires_at,
            created_by_id=created_by_id,
            demo_data=demo_data,
            demo_metadata={"template_type": template_type, "generated_at": datetime.now(timezone.utc).isoformat()}
        )
        
        self.db.add(demo)
        self.db.commit()
        self.db.refresh(demo)
        logger.info(f"Demo generated: {demo.demo_token}")
        return demo
    
    def _infer_template_type(self, service_code: str) -> str:
        mapping = {
            "automated_booking": DemoTemplateType.BOOKING,
            "business_website": DemoTemplateType.WEBSITE,
            "whatsapp_ai_assistant": DemoTemplateType.WHATSAPP,
            "automated_invoice": DemoTemplateType.INVOICE,
            "crm": DemoTemplateType.CRM,
            "sales_dashboard": DemoTemplateType.DASHBOARD,
        }
        return mapping.get(service_code, DemoTemplateType.GENERIC)
    
    def _generate_title(self, company, service) -> str:
        company_name = company.name if company else "Your Company"
        if service:
            return f"عرض تقديم {service.name} - {company_name}"
        return f"عرض توضيحي - {company_name}"
    
    def _generate_description(self, service, template_type) -> str:
        if service and service.description:
            return service.description
        descriptions = {
            DemoTemplateType.BOOKING: "نظام حجز إلكتروني متكامل",
            DemoTemplateType.WEBSITE: "موقع إلكتروني احترافي",
            DemoTemplateType.WHATSAPP: "مساعد ذكي على واتساب",
        }
        return descriptions.get(template_type, "عرض توضيحي للحل المقترح")
    
    def _generate_benefits(self, service_code: str, company) -> List[str]:
        benefits_map = {
            "business_website": ["ظهور احترافي", "جذب عملاء جدد", "متجاوب مع الأجهزة"],
            "automated_booking": ["حجز 24/7", "تقليل المكالمات", "تذكيرات تلقائية"],
            "whatsapp_ai_assistant": ["رد فوري 24/7", "دعم متعدد اللغات"],
            "google_review_automation": ["زيادة التقييمات", "تحسين الترتيب"],
            "crm": ["متابعة شاملة", "تقارير تفصيلية"],
        }
        return benefits_map.get(service_code, ["حل مخصص", "دعم فني مستمر"])
    
    def get_public_demo(self, demo_token: str) -> Dict[str, Any]:
        demo = self.demo_repo.get_accessible_by_token(demo_token)
        if not demo:
            expired = self.demo_repo.get_by_token(demo_token)
            if expired and not expired.is_accessible():
                raise BadRequestException("Demo has expired")
            raise NotFoundException("Demo", demo_token)
        
        self.demo_repo.record_view(demo.id)
        
        data = {
            "demo_token": demo.demo_token, "title": demo.title,
            "description": demo.description, "template_type": demo.template_type,
            "company_name": demo.company_name, "company_industry": demo.company_industry,
            "company_city": demo.company_city,
            "recommended_service_name": demo.recommended_service_name,
            "solution_description": demo.solution_description,
            "key_features": demo.key_features or [],
            "benefits": demo.benefits or [],
            "demo_data": demo.demo_data or {},
            "estimated_price": demo.estimated_price,
            "monthly_price": demo.monthly_price,
            "currency": demo.currency,
            "is_expired": demo.is_expired(),
            "status": demo.status if hasattr(demo, 'status') else "active"
        }
        
        if demo.is_expired() and data.get("status") not in ["accepted", "rejected", "converted"]:
            data["status"] = "expired"
        
        return data
    
    def list_demos(self, page: int = 1, per_page: int = 20, **filters):
        return self.demo_repo.list_demos(page=page, per_page=per_page, **filters)
    
    def get_demo(self, demo_id: int) -> Demo:
        demo = self.demo_repo.get(demo_id)
        if not demo:
            raise NotFoundException("Demo", str(demo_id))
        return demo
    
    def get_stats(self) -> Dict[str, Any]:
        return self.demo_repo.get_stats()
