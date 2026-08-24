"""Audit service"""

from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog
from app.core.logging import get_logger

logger = get_logger(__name__)


class AuditService:
    def __init__(self, db: Session):
        self.db = db
    
    def log_action(
        self, user_id: Optional[int], action: str, resource: str,
        resource_id: Optional[str] = None, details: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None, user_agent: Optional[str] = None
    ):
        try:
            log = AuditLog(
                user_id=user_id, action=action, resource=resource,
                resource_id=resource_id, details=details,
                ip_address=ip_address, user_agent=user_agent
            )
            self.db.add(log)
            self.db.commit()
        except Exception as e:
            logger.error(f"Failed to create audit log: {str(e)}")
