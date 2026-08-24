"""Mock email provider for testing"""

from typing import Dict, Any, Optional
import uuid

from app.providers.email.base_provider import BaseEmailProvider, EmailSendResult
from app.core.logging import get_logger

logger = get_logger(__name__)


class MockEmailProvider(BaseEmailProvider):
    """Mock email provider for testing and development"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.name = "mock_email"
        self.sent_emails = []
    
    def validate_config(self) -> bool:
        return True
    
    def send_email(
        self, to_email: str, subject: str, body: str,
        from_name: Optional[str] = None, from_email: Optional[str] = None,
        reply_to: Optional[str] = None
    ) -> EmailSendResult:
        """Mock send email"""
        message_id = f"mock-{uuid.uuid4().hex[:12]}"
        email_data = {
            "message_id": message_id, "to": to_email,
            "subject": subject, "body": body,
            "from_name": from_name, "from_email": from_email,
            "reply_to": reply_to
        }
        self.sent_emails.append(email_data)
        logger.info(f"[MOCK EMAIL] To: {to_email}, Subject: {subject}")
        return EmailSendResult(
            success=True, provider_message_id=message_id,
            response_data=email_data
        )
    
    def get_provider_info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "display_name": "Mock Email Provider",
            "description": "Mock provider for testing",
            "is_mock": True
        }
