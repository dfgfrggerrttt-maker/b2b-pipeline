"""Dashboard service"""

from sqlalchemy.orm import Session
from sqlalchemy import func, text
from datetime import datetime, timedelta
from typing import Dict, Any, List

from app.models.user import User, Role
from app.models.audit_log import AuditLog
from app.core.constants import AuditAction
from app.core.logging import get_logger

logger = get_logger(__name__)


class DashboardService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_stats(self) -> Dict[str, Any]:
        total_users = self.db.query(User).filter(User.is_deleted == False).count()
        active_users = self.db.query(User).filter(
            User.is_deleted == False, User.is_active == True
        ).count()
        inactive_users = total_users - active_users
        total_roles = self.db.query(Role).filter(Role.is_active == True).count()
        total_audit_logs = self.db.query(AuditLog).count()
        
        yesterday = datetime.utcnow() - timedelta(days=1)
        recent_logins = self.db.query(AuditLog).filter(
            AuditLog.action == AuditAction.USER_LOGIN,
            AuditLog.created_at >= yesterday
        ).count()
        
        failed_logins = 0
        recent_login_logs = self.db.query(AuditLog).filter(
            AuditLog.action == AuditAction.USER_LOGIN,
            AuditLog.created_at >= yesterday
        ).all()
        for log in recent_login_logs:
            if log.details and isinstance(log.details, dict):
                if log.details.get('success') == False:
                    failed_logins += 1
        
        return {
            "total_users": total_users, "active_users": active_users,
            "inactive_users": inactive_users, "total_roles": total_roles,
            "total_audit_logs": total_audit_logs,
            "recent_logins": recent_logins,
            "failed_login_attempts": failed_logins
        }
    
    def get_recent_activity(self, limit: int = 20) -> List[Dict[str, Any]]:
        logs = self.db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
        activities = []
        for log in logs:
            user_email = log.user.email if log.user else None
            activities.append({
                "id": log.id, "action": log.action, "resource": log.resource,
                "resource_id": log.resource_id, "user_email": user_email,
                "created_at": log.created_at
            })
        return activities
    
    def get_top_actions(self, days: int = 7) -> Dict[str, int]:
        since = datetime.utcnow() - timedelta(days=days)
        results = self.db.query(
            AuditLog.action, func.count(AuditLog.id).label('count')
        ).filter(AuditLog.created_at >= since
        ).group_by(AuditLog.action
        ).order_by(func.count(AuditLog.id).desc()).limit(10).all()
        return {action: count for action, count in results}
    
    def get_system_health(self) -> Dict[str, Any]:
        db_status = "ok"
        try:
            self.db.execute(text("SELECT 1"))
        except Exception as e:
            db_status = "error"
            logger.error(f"Database health check failed: {str(e)}")
        return {
            "database": db_status,
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0"
        }
    
    def get_complete_dashboard(self) -> Dict[str, Any]:
        return {
            "stats": self.get_stats(),
            "recent_activity": self.get_recent_activity(),
            "top_actions": self.get_top_actions(),
            "system_health": self.get_system_health()
        }
