"""Mock WhatsApp provider for testing"""

from typing import Dict, Any, Optional
import uuid

from app.providers.whatsapp.base_provider import BaseWhatsAppProvider, WhatsAppSendResult
from app.core.logging import get_logger

logger = get_logger(__name__)


class MockWhatsAppProvider(BaseWhatsAppProvider):
    """Mock WhatsApp provider for testing"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.name = "mock_whatsapp"
        self.sent_messages = []
    
    def validate_config(self) -> bool:
        return True
    
    def send_message(
        self, phone_number: str, message: str,
        template_name: Optional[str] = None,
        template_params: Optional[Dict[str, Any]] = None
    ) -> WhatsAppSendResult:
        """Mock send WhatsApp message"""
        message_id = f"mock-wa-{uuid.uuid4().hex[:12]}"
        msg_data = {
            "message_id": message_id, "phone": phone_number,
            "message": message, "template_name": template_name,
            "template_params": template_params
        }
        self.sent_messages.append(msg_data)
        logger.info(f"[MOCK WHATSAPP] To: {phone_number}, Message: {message[:50]}...")
        return WhatsAppSendResult(
            success=True, provider_message_id=message_id,
            response_data=msg_data
        )
    
    def get_provider_info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "display_name": "Mock WhatsApp Provider",
            "description": "Mock provider for testing",
            "is_mock": True
        }
