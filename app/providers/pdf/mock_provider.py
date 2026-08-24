"""Mock PDF provider for testing"""

from typing import Dict, Any
import uuid

from app.providers.pdf.base_provider import BasePDFProvider, PDFResult
from app.core.logging import get_logger

logger = get_logger(__name__)


class MockPDFProvider(BasePDFProvider):
    """Mock PDF provider for testing"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.name = "mock_pdf"
        self.generated_pdfs = []
    
    def validate_config(self) -> bool:
        return True
    
    def generate_proposal_pdf(self, proposal_data: Dict[str, Any]) -> PDFResult:
        """Generate mock proposal PDF"""
        file_name = f"proposal-{uuid.uuid4().hex[:8]}.pdf"
        pdf_url = f"/mock-pdfs/{file_name}"
        self.generated_pdfs.append({
            "type": "proposal", "file_name": file_name, "data": proposal_data
        })
        logger.info(f"[MOCK PDF] Generated proposal: {file_name}")
        return PDFResult(
            success=True, pdf_url=pdf_url, file_name=file_name,
            metadata={"provider": self.name, "mock": True}
        )
    
    def generate_invoice_pdf(self, invoice_data: Dict[str, Any]) -> PDFResult:
        """Generate mock invoice PDF"""
        file_name = f"invoice-{uuid.uuid4().hex[:8]}.pdf"
        pdf_url = f"/mock-pdfs/{file_name}"
        self.generated_pdfs.append({
            "type": "invoice", "file_name": file_name, "data": invoice_data
        })
        logger.info(f"[MOCK PDF] Generated invoice: {file_name}")
        return PDFResult(
            success=True, pdf_url=pdf_url, file_name=file_name,
            metadata={"provider": self.name, "mock": True}
        )
    
    def get_provider_info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "display_name": "Mock PDF Provider",
            "description": "Mock provider for testing",
            "is_mock": True
        }
