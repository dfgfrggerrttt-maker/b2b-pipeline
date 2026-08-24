"""Base WhatsApp provider interface"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class WhatsAppSendResult:
    """Result from sending a WhatsApp message"""
    success: bool
    provider_message_id: Optional[str] = None
    error: Optional[str] = None
    response_data: Optional[Dict[str, Any]] = None


class BaseWhatsAppProvider(ABC):
    """Base class for WhatsApp providers"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = self.__class__.__name__
    
    @abstractmethod
    def validate_config(self) -> bool:
        pass
    
    @abstractmethod
    def send_message(
        self, phone_number: str, message: str,
        template_name: Optional[str] = None,
        template_params: Optional[Dict[str, Any]] = None
    ) -> WhatsAppSendResult:
        """Send a WhatsApp message"""
        pass
    
    @abstractmethod
    def get_provider_info(self) -> Dict[str, Any]:
        pass
