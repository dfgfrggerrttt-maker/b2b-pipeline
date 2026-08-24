"""Hunter endpoints"""

from fastapi import APIRouter, Depends, Request, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.hunter import ManualImportRequest, ManualImportResponse, DeduplicationCheckRequest, DeduplicationCheckResponse
from app.services.hunter_service import HunterService
from app.api.deps import get_current_active_user, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/hunter", tags=["Hunter"])


@router.get("/providers")
def list_providers(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all available hunter providers"""
    service = HunterService(db)
    return service.list_providers()


@router.post("/import", response_model=ManualImportResponse)
def import_companies(
    request: Request,
    import_data: ManualImportRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Import companies from JSON data"""
    service = HunterService(db)
    result = service.import_companies(
        source_name=import_data.source_name,
        companies_data=import_data.companies,
        country_code=import_data.country_code,
        skip_duplicates=import_data.skip_duplicates,
        update_existing=import_data.update_existing
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.COMPANY_CREATE,
        resource=ResourceType.COMPANY,
        details={"action": "bulk_import", "source": import_data.source_name, "created": result["created"]},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return ManualImportResponse(**result)


@router.post("/check-duplicate", response_model=DeduplicationCheckResponse)
def check_duplicate(
    check_data: DeduplicationCheckRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Check for duplicate companies"""
    service = HunterService(db)
    return service.check_duplicate(
        name=check_data.name, city=check_data.city,
        country_id=check_data.country_id,
        phone=check_data.phone, email=check_data.email,
        website=check_data.website
    )
