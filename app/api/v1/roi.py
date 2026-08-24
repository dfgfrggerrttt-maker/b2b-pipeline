"""ROI endpoints"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.roi import ROICalculationRequest, ROICalculationResponse, ROISummary
from app.services.roi_calculator_service import ROICalculatorService
from app.api.deps import get_current_active_user, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/roi", tags=["ROI"])


@router.post("/calculate", response_model=ROICalculationResponse)
def calculate_roi(
    request: Request,
    calc_request: ROICalculationRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Calculate ROI for a lead"""
    service = ROICalculatorService(db)
    calculation = service.calculate_roi(
        lead_id=calc_request.lead_id,
        service_code=calc_request.service_code,
        custom_parameters=calc_request.custom_parameters
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.ROI_CALCULATE,
        resource=ResourceType.ROI_CALCULATION, resource_id=str(calculation.id),
        details={"lead_id": calc_request.lead_id, "roi_percentage": calculation.roi_percentage},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return calculation


@router.get("/summary/{lead_id}", response_model=ROISummary)
def get_roi_summary(
    lead_id: int,
    service_code: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get ROI summary for a lead"""
    service = ROICalculatorService(db)
    return service.get_roi_summary(lead_id, service_code)


@router.get("/latest/{lead_id}", response_model=ROICalculationResponse)
def get_latest_roi(
    lead_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get latest ROI calculation for a lead"""
    service = ROICalculatorService(db)
    calculation = service.get_latest_calculation(lead_id)
    if not calculation:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("ROICalculation", f"for lead {lead_id}")
    return calculation
