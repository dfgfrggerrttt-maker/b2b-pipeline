"""WhatsApp provider registry"""

from typing import Dict, Type, Optional

from app.providers.whatsapp.base_provider import BaseWhatsAppProvider
from app.providers.whatsapp.mock_provider import MockWhatsAppProvider
from app.core.logging import get_logger

logger = get_logger(__name__)


class WhatsAppProviderRegistry:
    """Registry for WhatsApp providers"""
    
    _providers: Dict[str, Type[BaseWhatsAppProvider]] = {}
    _instances: Dict[str, BaseWhatsAppProvider] = {}
    
    @classmethod
    def register(cls, name: str, provider_class: Type[BaseWhatsAppProvider]):
        cls._providers[name] = provider_class
        logger.info(f"Registered WhatsApp provider: {name}")
    
    @classmethod
    def get_provider(cls, name: str = "mock_whatsapp", config: Optional[Dict] = None) -> Optional[BaseWhatsAppProvider]:
        if name not in cls._providers:
            return None
        if name not in cls._instances or config:
            try:
                cls._instances[name] = cls._providers[name](config or {})
            except Exception as e:
                logger.error(f"Error creating WhatsApp provider {name}: {str(e)}")
                return None
        return cls._instances[name]
    
    @classmethod
    def list_providers(cls) -> Dict[str, Dict]:
        result = {}
        for name in cls._providers.keys():
            provider = cls.get_provider(name)
            if provider:
                result[name] = provider.get_provider_info()
        return result


# Register default providers
WhatsAppProviderRegistry.register("mock_whatsapp", MockWhatsAppProvider)
