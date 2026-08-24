"""Email provider registry"""

from typing import Dict, Type, Optional

from app.providers.email.base_provider import BaseEmailProvider
from app.providers.email.mock_provider import MockEmailProvider
from app.providers.email.smtp_provider import SMTPProvider
from app.core.logging import get_logger

logger = get_logger(__name__)


class EmailProviderRegistry:
    """Registry for email providers"""
    
    _providers: Dict[str, Type[BaseEmailProvider]] = {}
    _instances: Dict[str, BaseEmailProvider] = {}
    
    @classmethod
    def register(cls, name: str, provider_class: Type[BaseEmailProvider]):
        cls._providers[name] = provider_class
        logger.info(f"Registered email provider: {name}")
    
    @classmethod
    def get_provider(cls, name: str = "mock_email", config: Optional[Dict] = None) -> Optional[BaseEmailProvider]:
        if name not in cls._providers:
            return None
        if name not in cls._instances or config:
            try:
                cls._instances[name] = cls._providers[name](config or {})
            except Exception as e:
                logger.error(f"Error creating email provider {name}: {str(e)}")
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
EmailProviderRegistry.register("mock_email", MockEmailProvider)
EmailProviderRegistry.register("smtp", SMTPProvider)
