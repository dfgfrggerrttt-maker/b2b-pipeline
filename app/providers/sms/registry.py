"""SMS provider registry"""

from typing import Dict, Type, Optional

from app.providers.sms.base_provider import BaseSMSProvider
from app.providers.sms.mock_provider import MockSMSProvider
from app.core.logging import get_logger

logger = get_logger(__name__)


class SMSProviderRegistry:
    """Registry for SMS providers"""
    
    _providers: Dict[str, Type[BaseSMSProvider]] = {}
    _instances: Dict[str, BaseSMSProvider] = {}
    
    @classmethod
    def register(cls, name: str, provider_class: Type[BaseSMSProvider]):
        cls._providers[name] = provider_class
        logger.info(f"Registered SMS provider: {name}")
    
    @classmethod
    def get_provider(cls, name: str = "mock_sms", config: Optional[Dict] = None) -> Optional[BaseSMSProvider]:
        if name not in cls._providers:
            return None
        if name not in cls._instances or config:
            try:
                cls._instances[name] = cls._providers[name](config or {})
            except Exception as e:
                logger.error(f"Error creating SMS provider {name}: {str(e)}")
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
SMSProviderRegistry.register("mock_sms", MockSMSProvider)
