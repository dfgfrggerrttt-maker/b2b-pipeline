"""Audit provider registry"""

from typing import Dict, Type, Optional, List

from app.providers.audit.base_provider import BaseAuditProvider
from app.providers.audit.website_audit_provider import WebsiteAuditProvider
from app.providers.audit.google_business_provider import GoogleBusinessAuditProvider
from app.core.logging import get_logger

logger = get_logger(__name__)


class AuditProviderRegistry:
    """Registry for audit providers"""
    
    _providers: Dict[str, Type[BaseAuditProvider]] = {}
    _instances: Dict[str, BaseAuditProvider] = {}
    
    @classmethod
    def register(cls, name: str, provider_class: Type[BaseAuditProvider]):
        """Register a provider"""
        cls._providers[name] = provider_class
        logger.info(f"Registered audit provider: {name}")
    
    @classmethod
    def get_provider(cls, name: str, config: Optional[Dict] = None) -> Optional[BaseAuditProvider]:
        """Get a provider instance"""
        if name not in cls._providers:
            logger.error(f"Audit provider not found: {name}")
            return None
        
        if name not in cls._instances or config:
            try:
                provider_class = cls._providers[name]
                cls._instances[name] = provider_class(config or {})
            except Exception as e:
                logger.error(f"Error creating audit provider {name}: {str(e)}")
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
    def get_all_providers(cls) -> List[BaseAuditProvider]:
        """Get all provider instances"""
        providers = []
        for name in cls._providers.keys():
            provider = cls.get_provider(name)
            if provider:
                providers.append(provider)
        return providers


# Register default providers
AuditProviderRegistry.register("website_audit", WebsiteAuditProvider)
AuditProviderRegistry.register("google_business_audit", GoogleBusinessAuditProvider)
