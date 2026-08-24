"""Unified provider registry for all outreach providers"""

from typing import Dict, Optional

from app.providers.email.registry import EmailProviderRegistry
from app.providers.email.base_provider import BaseEmailProvider
from app.providers.whatsapp.registry import WhatsAppProviderRegistry
from app.providers.whatsapp.base_provider import BaseWhatsAppProvider
from app.providers.sms.registry import SMSProviderRegistry
from app.providers.sms.base_provider import BaseSMSProvider
from app.providers.pdf.registry import PDFProviderRegistry
from app.providers.pdf.base_provider import BasePDFProvider
from app.core.logging import get_logger

logger = get_logger(__name__)


class ProviderRegistry:
    """Unified registry for all providers"""
    
    @classmethod
    def get_email_provider(cls, name: str = "mock_email", config: Optional[Dict] = None) -> Optional[BaseEmailProvider]:
        """Get email provider"""
        return EmailProviderRegistry.get_provider(name, config)
    
    @classmethod
    def get_whatsapp_provider(cls, name: str = "mock_whatsapp", config: Optional[Dict] = None) -> Optional[BaseWhatsAppProvider]:
        """Get WhatsApp provider"""
        return WhatsAppProviderRegistry.get_provider(name, config)
    
    @classmethod
    def get_sms_provider(cls, name: str = "mock_sms", config: Optional[Dict] = None) -> Optional[BaseSMSProvider]:
        """Get SMS provider"""
        return SMSProviderRegistry.get_provider(name, config)
    
    @classmethod
    def get_pdf_provider(cls, name: str = "mock_pdf", config: Optional[Dict] = None) -> Optional[BasePDFProvider]:
        """Get PDF provider"""
        return PDFProviderRegistry.get_provider(name, config)
    
    @classmethod
    def list_all_providers(cls) -> Dict[str, Dict]:
        """List all providers by category"""
        return {
            "email": EmailProviderRegistry.list_providers(),
            "whatsapp": WhatsAppProviderRegistry.list_providers(),
            "sms": SMSProviderRegistry.list_providers(),
            "pdf": PDFProviderRegistry.list_providers()
        }
