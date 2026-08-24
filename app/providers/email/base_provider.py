"""Base email provider interface"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class EmailSendResult:
    """Result from sending an email"""
    success: bool
    provider_message_id: Optional[str] = None
    error: Optional[str] = None
    response_data: Optional[Dict[str, Any]] = None


class BaseEmailProvider(ABC):
    """Base class for email providers"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = self.__class__.__name__
    
    @abstractmethod
    def validate_config(self) -> bool:
        """Validate provider configuration"""
        pass
    
    @abstractmethod
    def send_email(
        self, to_email: str, subject: str, body: str,
        from_name: Optional[str] = None, from_email: Optional[str] = None,
        reply_to: Optional[str] = None
    ) -> EmailSendResult:
        """Send an email"""
        pass
    
    @abstractmethod
    def get_provider_info(self) -> Dict[str, Any]:
        """Get provider information"""
        pass
