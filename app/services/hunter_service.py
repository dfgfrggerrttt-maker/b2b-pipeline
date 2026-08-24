"""Hunter service"""

from sqlalchemy.orm import Session
from typing import List, Dict, Any
import uuid

from app.services.company_service import CompanyService
from app.providers.hunter.registry import HunterProviderRegistry
from app.repositories.country_repository import CountryRepository
from app.core.exceptions import BadRequestException, NotFoundException
from app.core.logging import get_logger

logger = get_logger(__name__)


class CountryRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_code(self, code: str):
        from app.models.country import Country
        return self.db.query(Country).filter(Country.code == code.upper()).first()


class HunterService:
    """Hunter business logic"""
    
    def __init__(self, db: Session):
        self.db = db
        self.company_service = CompanyService(db)
        self.country_repo = CountryRepository(db)
    
    def list_providers(self) -> Dict[str, Dict]:
        """List all available hunter providers"""
        return HunterProviderRegistry.list_providers()
    
    def get_provider_info(self, provider_name: str) -> Dict[str, Any]:
        """Get provider information"""
        provider = HunterProviderRegistry.get_provider(provider_name)
        if not provider:
            raise NotFoundException("Provider", provider_name)
        return provider.get_provider_info()
    
    def import_companies(
        self, source_name: str, companies_data: List[Dict[str, Any]],
        country_code: str, skip_duplicates: bool = True,
        update_existing: bool = False
    ) -> Dict[str, Any]:
        """Import companies from a provider"""
        country = self.country_repo.get_by_code(country_code)
        if not country:
            raise NotFoundException("Country", country_code)
        
        provider = HunterProviderRegistry.get_provider(source_name)
        if not provider:
            raise NotFoundException("Provider", source_name)
        
        result = {
            "task_id": str(uuid.uuid4()),
            "source": source_name,
            "total_received": len(companies_data),
            "created": 0, "updated": 0,
            "skipped_duplicates": 0, "failed": 0,
            "errors": [], "company_ids": []
        }
        
        for idx, company_data in enumerate(companies_data):
            try:
                normalized = provider.normalize_company_data(company_data)
                normalized["country_id"] = country.id
                
                if not provider.validate_company_data(normalized):
                    result["failed"] += 1
                    result["errors"].append({"index": idx, "error": "Validation failed"})
                    continue
                
                # Check duplicates
                is_duplicate, duplicates = self.company_service.check_duplicate(
                    name=normalized["name"],
                    city=normalized["city"],
                    country_id=country.id,
                    phone=normalized.get("phone"),
                    email=normalized.get("email"),
                    website=normalized.get("website")
                )
                
                if is_duplicate:
                    if skip_duplicates:
                        result["skipped_duplicates"] += 1
                        continue
                    if update_existing:
                        self.company_service.update_company(duplicates[0].id, normalized)
                        result["updated"] += 1
                        result["company_ids"].append(duplicates[0].company_id)
                        continue
                
                company, was_duplicate = self.company_service.create_company(
                    normalized, skip_duplicate_check=True
                )
                
                if was_duplicate:
                    result["skipped_duplicates"] += 1
                else:
                    result["created"] += 1
                    result["company_ids"].append(company.company_id)
                
            except Exception as e:
                result["failed"] += 1
                result["errors"].append({"index": idx, "error": str(e)})
                logger.error(f"Error importing company at index {idx}: {str(e)}")
        
        logger.info(
            f"Import completed: {result['created']} created, "
            f"{result['updated']} updated, {result['skipped_duplicates']} duplicates, "
            f"{result['failed']} failed"
        )
        return result
    
    def import_from_csv(
        self, csv_content: str, country_code: str, skip_duplicates: bool = True
    ) -> Dict[str, Any]:
        """Import companies from CSV"""
        provider = HunterProviderRegistry.get_provider("manual")
        if not provider:
            raise BadRequestException("Manual provider not available")
        
        harvest_result = provider.import_from_csv(csv_content, country_code)
        if not harvest_result.success and not harvest_result.data:
            raise BadRequestException(f"CSV import failed: {harvest_result.error}")
        
        return self.import_companies(
            source_name="manual",
            companies_data=harvest_result.data,
            country_code=country_code,
            skip_duplicates=skip_duplicates
        )
    
    def import_from_json(
        self, json_content: str, country_code: str, skip_duplicates: bool = True
    ) -> Dict[str, Any]:
        """Import companies from JSON"""
        provider = HunterProviderRegistry.get_provider("manual")
        if not provider:
            raise BadRequestException("Manual provider not available")
        
        harvest_result = provider.import_from_json(json_content, country_code)
        if not harvest_result.success and not harvest_result.data:
            raise BadRequestException(f"JSON import failed: {harvest_result.error}")
        
        return self.import_companies(
            source_name="manual",
            companies_data=harvest_result.data,
            country_code=country_code,
            skip_duplicates=skip_duplicates
        )
    
    def check_duplicate(
        self, name: str, city: str, country_id: int,
        phone: str = None, email: str = None, website: str = None
    ) -> Dict[str, Any]:
        """Check for duplicate companies"""
        is_duplicate, duplicates = self.company_service.check_duplicate(
            name, city, country_id, phone, email, website
        )
        return {
            "is_duplicate": is_duplicate,
            "duplicates": [
                {
                    "id": d.id, "company_id": d.company_id, "name": d.name,
                    "city": d.city, "phone": d.phone, "email": d.email,
                    "website": d.website
                }
                for d in duplicates
            ],
            "similarity_score": 1.0 if is_duplicate else 0.0
        }
