"""Mock SMS provider for testing"""

from typing import Dict, Any, Optional
import uuid

from app.providers.sms.base_provider import BaseSMSProvider, SMSSendResult
from app.core.logging import get_logger

logger = get_logger(__name__)


class MockSMSProvider(BaseSMSProvider):
    """Mock SMS provider for testing"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.name = "mock_sms"
        self.sent_messages = []
    
    def validate_config(self) -> bool:
        return True
    
    def send_sms(
        self, phone_number: str, message: str,
        sender_id: Optional[str] = None
    ) -> SMSSendResult:
        """Mock send SMS"""
        message_id = f"mock-sms-{uuid.uuid4().hex[:12]}"
        msg_data = {
            "message_id": message_id, "phone": phone_number,
            "message": message, "sender_id": sender_id
        }
        self.sent_messages.append(msg_data)
        logger.info(f"[MOCK SMS] To: {phone_number}, Message: {message[:50]}...")
        return SMSSendResult(
            success=True, provider_message_id=message_id,
            response_data=msg_data
        )
    
    def get_provider_info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "display_name": "Mock SMS Provider",
            "description": "Mock provider for testing",
            "is_mock": True
        }
