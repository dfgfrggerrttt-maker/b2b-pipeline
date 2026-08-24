"""Manual import provider"""

from typing import List, Dict, Any, Optional
import csv
import io
import json

from app.providers.hunter.base_provider import BaseHunterProvider, HunterResult
from app.core.logging import get_logger

logger = get_logger(__name__)


class ManualHunterProvider(BaseHunterProvider):
    """Provider for manual data import (CSV, JSON, API)"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.name = "manual"
    
    def validate_config(self) -> bool:
        return True
    
    def harvest(
        self,
        country_code: str,
        city: Optional[str] = None,
        industry_code: Optional[str] = None,
        query: Optional[str] = None,
        limit: int = 100
    ) -> HunterResult:
        """Manual provider doesn't harvest automatically"""
        return HunterResult(
            success=True,
            source=self.name,
            data=[],
            total_found=0,
            metadata={"note": "Use import methods for manual data"}
        )
    
    def import_from_list(
        self, companies: List[Dict[str, Any]], country_code: str
    ) -> HunterResult:
        """Import companies from a list"""
        normalized_data = []
        errors = []
        
        for idx, company in enumerate(companies):
            try:
                normalized = self.normalize_company_data(company)
                normalized["country_code"] = country_code
                
                if not self.validate_company_data(normalized):
                    errors.append({"index": idx, "error": "Validation failed", "data": company})
                    continue
                
                normalized_data.append(normalized)
            except Exception as e:
                errors.append({"index": idx, "error": str(e), "data": company})
                logger.error(f"Error processing company at index {idx}: {str(e)}")
        
        return HunterResult(
            success=len(errors) == 0 or len(normalized_data) > 0,
            source=self.name,
            data=normalized_data,
            total_found=len(normalized_data),
            error=f"{len(errors)} errors occurred" if errors else None,
            metadata={"errors": errors}
        )
    
    def import_from_csv(self, csv_data: str, country_code: str) -> HunterResult:
        """Import companies from CSV string"""
        try:
            reader = csv.DictReader(io.StringIO(csv_data))
            companies = list(reader)
            return self.import_from_list(companies, country_code)
        except Exception as e:
            logger.error(f"CSV import error: {str(e)}")
            return HunterResult(success=False, source=self.name, error=f"CSV parsing error: {str(e)}")
    
    def import_from_json(self, json_data: str, country_code: str) -> HunterResult:
        """Import companies from JSON string"""
        try:
            data = json.loads(json_data)
            if not isinstance(data, list):
                data = [data]
            return self.import_from_list(data, country_code)
        except Exception as e:
            logger.error(f"JSON import error: {str(e)}")
            return HunterResult(success=False, source=self.name, error=f"JSON parsing error: {str(e)}")
    
    def get_provider_info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "display_name": "Manual Import",
            "description": "Import companies manually via CSV, JSON, or API",
            "supported_formats": ["csv", "json", "list"],
            "requires_config": False,
            "supports_automatic_harvest": False
        }
