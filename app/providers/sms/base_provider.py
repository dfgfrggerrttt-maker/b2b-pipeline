"""Base SMS provider interface"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class SMSSendResult:
    """Result from sending an SMS"""
    success: bool
    provider_message_id: Optional[str] = None
    error: Optional[str] = None
    response_data: Optional[Dict[str, Any]] = None


class BaseSMSProvider(ABC):
    """Base class for SMS providers"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = self.__class__.__name__
    
    @abstractmethod
    def validate_config(self) -> bool:
        pass
    
    @abstractmethod
    def send_sms(
        self, phone_number: str, message: str,
        sender_id: Optional[str] = None
    ) -> SMSSendResult:
        """Send an SMS"""
        pass
    
    @abstractmethod
    def get_provider_info(self) -> Dict[str, Any]:
        pass
