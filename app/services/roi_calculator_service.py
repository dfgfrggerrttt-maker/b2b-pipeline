"""ROI Calculator service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from datetime import datetime, timezone

from app.models.roi_calculation import ROICalculation
from app.models.lead import Lead
from app.models.service import Service
from app.repositories.lead_repository import LeadRepository
from app.repositories.service_repository import ServiceRepository
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.logging import get_logger

logger = get_logger(__name__)


INDUSTRY_PARAMETERS = {
    "clinics": {"avg_appointment_value": 150, "avg_daily_appointments": 20, "avg_staff_hourly_cost": 25},
    "dental_clinics": {"avg_appointment_value": 250, "avg_daily_appointments": 15, "avg_staff_hourly_cost": 30},
    "restaurants": {"avg_order_value": 50, "avg_daily_orders": 100, "avg_staff_hourly_cost": 15},
    "salons": {"avg_appointment_value": 80, "avg_daily_appointments": 15, "avg_staff_hourly_cost": 20},
    "default": {"avg_transaction_value": 100, "avg_daily_transactions": 30, "avg_staff_hourly_cost": 20},
}


SERVICE_ROI_MODELS = {
    "business_website": {"revenue_increase_factor": 0.25, "cost_saving_factor": 0.1},
    "automated_booking": {"revenue_increase_factor": 0.15, "cost_saving_factor": 0.30},
    "whatsapp_ai_assistant": {"revenue_increase_factor": 0.10, "cost_saving_factor": 0.40},
    "google_review_automation": {"revenue_increase_factor": 0.20, "cost_saving_factor": 0.05},
    "crm": {"revenue_increase_factor": 0.18, "cost_saving_factor": 0.25},
}


class ROICalculatorService:
    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.service_repo = ServiceRepository(db)
    
    def calculate_roi(
        self, lead_id: int, service_code: Optional[str] = None,
        custom_parameters: Optional[Dict[str, Any]] = None
    ) -> ROICalculation:
        lead = self.lead_repo.get_with_relations(lead_id)
        if not lead:
            raise NotFoundException("Lead", str(lead_id))
        
        service = None
        if service_code:
            service = self.service_repo.get_by_code(service_code)
            if not service:
                raise NotFoundException("Service", service_code)
        elif lead.matched_service:
            service = lead.matched_service
        else:
            raise BadRequestException("No service specified or matched")
        
        industry_code = lead.company.industry.code if lead.company.industry else "default"
        industry_params = INDUSTRY_PARAMETERS.get(industry_code, INDUSTRY_PARAMETERS["default"])
        roi_model = SERVICE_ROI_MODELS.get(service.code, {"revenue_increase_factor": 0.10, "cost_saving_factor": 0.15})
        
        params = {**industry_params, **roi_model}
        if custom_parameters:
            params.update(custom_parameters)
        
        working_days = 22
        avg_daily = params.get("avg_daily_transactions") or params.get("avg_daily_appointments") or params.get("avg_daily_orders") or 30
        staff_cost = params.get("avg_staff_hourly_cost", 20)
        
        manual_hours = avg_daily * 0.3 * (10/60) * working_days
        current_monthly_cost = manual_hours * staff_cost
        
        cost_saving_factor = params.get("cost_saving_factor", 0.15)
        estimated_monthly_cost = current_monthly_cost * (1 - cost_saving_factor)
        estimated_monthly_saving = current_monthly_cost - estimated_monthly_cost
        
        avg_value = params.get("avg_transaction_value") or params.get("avg_appointment_value") or params.get("avg_order_value") or 100
        current_monthly_revenue = avg_daily * working_days * avg_value
        
        revenue_increase_factor = params.get("revenue_increase_factor", 0.10)
        estimated_monthly_revenue = current_monthly_revenue * (1 + revenue_increase_factor)
        estimated_monthly_revenue_increase = estimated_monthly_revenue - current_monthly_revenue
        
        implementation_cost = service.base_price
        monthly_service_cost = service.monthly_price or 0
        
        total_first_year_cost = implementation_cost + (monthly_service_cost * 12)
        total_monthly_benefit = estimated_monthly_saving + estimated_monthly_revenue_increase
        total_first_year_benefit = total_monthly_benefit * 12
        
        if total_first_year_cost > 0:
            roi_percentage = ((total_first_year_benefit - total_first_year_cost) / total_first_year_cost) * 100
        else:
            roi_percentage = 0
        
        if total_monthly_benefit > 0:
            payback_months = implementation_cost / total_monthly_benefit
        else:
            payback_months = 999
        
        disclaimer = (
            "⚠️ ESTIMATED VALUES ONLY. These calculations are estimates based on "
            "industry averages. Actual results may vary significantly."
        )
        
        calculation = ROICalculation(
            lead_id=lead_id, service_code=service.code,
            input_parameters=params,
            current_monthly_cost=round(current_monthly_cost, 2),
            estimated_monthly_cost=round(estimated_monthly_cost, 2),
            estimated_monthly_saving=round(estimated_monthly_saving, 2),
            current_monthly_revenue=round(current_monthly_revenue, 2),
            estimated_monthly_revenue=round(estimated_monthly_revenue, 2),
            estimated_monthly_revenue_increase=round(estimated_monthly_revenue_increase, 2),
            implementation_cost=round(implementation_cost, 2),
            monthly_service_cost=round(monthly_service_cost, 2),
            total_first_year_cost=round(total_first_year_cost, 2),
            total_first_year_benefit=round(total_first_year_benefit, 2),
            roi_percentage=round(roi_percentage, 2),
            payback_months=round(payback_months, 2),
            calculation_breakdown={"industry_parameters": industry_params, "service_roi_model": roi_model},
            disclaimer=disclaimer,
            calculation_version="1.0"
        )
        
        self.db.add(calculation)
        self.db.commit()
        self.db.refresh(calculation)
        logger.info(f"ROI calculated for lead {lead.lead_id}: {roi_percentage:.1f}%")
        return calculation
    
    def get_latest_calculation(self, lead_id: int) -> Optional[ROICalculation]:
        return self.db.query(ROICalculation).filter(
            ROICalculation.lead_id == lead_id
        ).order_by(ROICalculation.created_at.desc()).first()
    
    def get_roi_summary(self, lead_id: int, service_code: Optional[str] = None) -> Dict[str, Any]:
        calculation = self.get_latest_calculation(lead_id)
        if not calculation:
            calculation = self.calculate_roi(lead_id, service_code)
        
        service = self.service_repo.get_by_code(calculation.service_code)
        total_monthly_benefit = calculation.estimated_monthly_saving + calculation.estimated_monthly_revenue_increase
        
        return {
            "lead_id": lead_id,
            "service_code": calculation.service_code,
            "service_name": service.name if service else calculation.service_code,
            "estimated_monthly_saving": calculation.estimated_monthly_saving,
            "estimated_monthly_revenue_increase": calculation.estimated_monthly_revenue_increase,
            "total_monthly_benefit": round(total_monthly_benefit, 2),
            "implementation_cost": calculation.implementation_cost,
            "monthly_service_cost": calculation.monthly_service_cost,
            "roi_percentage": calculation.roi_percentage,
            "payback_months": calculation.payback_months,
            "disclaimer": calculation.disclaimer
        }
