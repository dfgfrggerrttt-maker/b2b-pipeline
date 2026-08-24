"""Analytics endpoints"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.analytics import DashboardResponse, DashboardKPIs
from app.services.analytics_service import AnalyticsService
from app.api.deps import get_current_active_user
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get complete dashboard data"""
    service = AnalyticsService(db)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.ANALYTICS_VIEW,
        resource=ResourceType.ANALYTICS_EVENT,
        details={"view_type": "dashboard", "days": days}
    )
    
    return service.get_complete_dashboard(days)


@router.get("/kpis", response_model=DashboardKPIs)
def get_kpis(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get dashboard KPIs"""
    service = AnalyticsService(db)
    return service.get_dashboard_kpis(days)


@router.get("/conversion-funnel")
def get_conversion_funnel(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get conversion funnel"""
    service = AnalyticsService(db)
    return service.get_conversion_funnel(days)


@router.get("/revenue/by-country")
def get_revenue_by_country(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get revenue breakdown by country"""
    service = AnalyticsService(db)
    return service.get_revenue_by_country(days)


@router.get("/revenue/by-service")
def get_revenue_by_service(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get revenue breakdown by service"""
    service = AnalyticsService(db)
    return service.get_revenue_by_service(days)


@router.get("/revenue/by-industry")
def get_revenue_by_industry(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get revenue breakdown by industry"""
    service = AnalyticsService(db)
    return service.get_revenue_by_industry(days)


@router.get("/performance-metrics")
def get_performance_metrics(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get performance metrics"""
    service = AnalyticsService(db)
    return service.get_performance_metrics(days)


@router.get("/recent-activity")
def get_recent_activity(
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get recent activity"""
    service = AnalyticsService(db)
    return service.get_recent_activity(limit)
