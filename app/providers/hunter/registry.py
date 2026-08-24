"""Hunter provider registry"""

from typing import Dict, Type, Optional

from app.providers.hunter.base_provider import BaseHunterProvider
from app.providers.hunter.manual_provider import ManualHunterProvider
from app.core.logging import get_logger

logger = get_logger(__name__)


class HunterProviderRegistry:
    """Registry for hunter providers"""
    
    _providers: Dict[str, Type[BaseHunterProvider]] = {}
    _instances: Dict[str, BaseHunterProvider] = {}
    
    @classmethod
    def register(cls, name: str, provider_class: Type[BaseHunterProvider]):
        """Register a provider"""
        cls._providers[name] = provider_class
        logger.info(f"Registered hunter provider: {name}")
    
    @classmethod
    def get_provider(cls, name: str, config: Optional[Dict] = None) -> Optional[BaseHunterProvider]:
        """Get a provider instance"""
        if name not in cls._providers:
            logger.error(f"Provider not found: {name}")
            return None
        
        if name not in cls._instances or config:
            try:
                provider_class = cls._providers[name]
                cls._instances[name] = provider_class(config or {})
            except Exception as e:
                logger.error(f"Error creating provider {name}: {str(e)}")
                return None
        
        return cls._instances[name]
    
    @classmethod
    def list_providers(cls) -> Dict[str, Dict]:
        """List all registered providers"""
        result = {}
        for name in cls._providers.keys():
            provider = cls.get_provider(name)
            if provider:
                result[name] = provider.get_provider_info()
        return result
    
    @classmethod
    def is_registered(cls, name: str) -> bool:
        """Check if provider is registered"""
        return name in cls._providers


# Register default providers
HunterProviderRegistry.register("manual", ManualHunterProvider)
