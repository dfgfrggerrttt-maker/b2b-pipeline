"""Base PDF provider interface"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class PDFResult:
    """Result from PDF generation"""
    success: bool
    pdf_url: Optional[str] = None
    pdf_bytes: Optional[bytes] = None
    file_name: Optional[str] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class BasePDFProvider(ABC):
    """Base class for PDF providers"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = self.__class__.__name__
    
    @abstractmethod
    def validate_config(self) -> bool:
        pass
    
    @abstractmethod
    def generate_proposal_pdf(self, proposal_data: Dict[str, Any]) -> PDFResult:
        """Generate PDF for a proposal"""
        pass
    
    @abstractmethod
    def generate_invoice_pdf(self, invoice_data: Dict[str, Any]) -> PDFResult:
        """Generate PDF for an invoice"""
        pass
    
    @abstractmethod
    def get_provider_info(self) -> Dict[str, Any]:
        pass
