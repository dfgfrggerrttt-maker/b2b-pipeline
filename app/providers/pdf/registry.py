"""PDF provider registry"""

from typing import Dict, Type, Optional

from app.providers.pdf.base_provider import BasePDFProvider
from app.providers.pdf.mock_provider import MockPDFProvider
from app.core.logging import get_logger

logger = get_logger(__name__)


class PDFProviderRegistry:
    """Registry for PDF providers"""
    
    _providers: Dict[str, Type[BasePDFProvider]] = {}
    _instances: Dict[str, BasePDFProvider] = {}
    
    @classmethod
    def register(cls, name: str, provider_class: Type[BasePDFProvider]):
        cls._providers[name] = provider_class
        logger.info(f"Registered PDF provider: {name}")
    
    @classmethod
    def get_provider(cls, name: str = "mock_pdf", config: Optional[Dict] = None) -> Optional[BasePDFProvider]:
        if name not in cls._providers:
            return None
        if name not in cls._instances or config:
            try:
                cls._instances[name] = cls._providers[name](config or {})
            except Exception as e:
                logger.error(f"Error creating PDF provider {name}: {str(e)}")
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
PDFProviderRegistry.register("mock_pdf", MockPDFProvider)
