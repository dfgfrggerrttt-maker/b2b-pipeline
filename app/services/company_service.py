"""Company service"""

from sqlalchemy.orm import Session
from typing import Optional, List, Tuple, Dict, Any

from app.models.company import Company, CompanyContact, CompanySource
from app.repositories.company_repository import CompanyRepository
from app.core.exceptions import NotFoundException, ConflictException
from app.core.logging import get_logger

logger = get_logger(__name__)


class CompanyService:
    def __init__(self, db: Session):
        self.db = db
        self.company_repo = CompanyRepository(db)
    
    def get_company(self, company_id: int) -> Company:
        company = self.company_repo.get_with_relations(company_id)
        if not company:
            raise NotFoundException("Company", str(company_id))
        return company
    
    def list_companies(self, page: int = 1, per_page: int = 20, **filters) -> Tuple[List[Company], int]:
        return self.company_repo.list_companies(page=page, per_page=per_page, **filters)
    
    def check_duplicate(
        self, name: str, city: str, country_id: int,
        phone: Optional[str] = None, email: Optional[str] = None,
        website: Optional[str] = None, exclude_id: Optional[int] = None
    ) -> Tuple[bool, List[Company]]:
        duplicates = self.company_repo.find_duplicates(
            name, city, country_id, phone, email, website, exclude_id
        )
        return len(duplicates) > 0, duplicates
    
    def create_company(self, data: Dict[str, Any], skip_duplicate_check: bool = False) -> Tuple[Company, bool]:
        # Check for duplicates
        if not skip_duplicate_check:
            is_duplicate, duplicates = self.check_duplicate(
                name=data["name"], city=data["city"], country_id=data["country_id"],
                phone=data.get("phone"), email=data.get("email"), website=data.get("website")
            )
            if is_duplicate:
                return duplicates[0], True
        
        company_id = self.company_repo.generate_company_id()
        dedup_hash = self.company_repo.generate_deduplication_hash(
            name=data["name"], city=data["city"], country_id=data["country_id"],
            phone=data.get("phone"), email=data.get("email"), website=data.get("website")
        )
        
        company = Company(
            company_id=company_id,
            name=data["name"].strip(),
            country_id=data["country_id"],
            city=data["city"].strip(),
            address=data.get("address"),
            industry_id=data.get("industry_id"),
            website=data.get("website"),
            phone=data.get("phone"),
            email=data.get("email", "").lower().strip() if data.get("email") else None,
            whatsapp=data.get("whatsapp"),
            google_business_url=data.get("google_business_url"),
            rating=data.get("rating"),
            review_count=data.get("review_count", 0),
            description=data.get("description"),
            source=data.get("source", "manual"),
            source_id=data.get("source_id"),
            deduplication_hash=dedup_hash
        )
        
        self.db.add(company)
        self.db.flush()
        
        # Add contacts
        for contact_data in data.get("contacts", []):
            contact = CompanyContact(
                company_id=company.id,
                contact_type=contact_data["contact_type"],
                value=contact_data["value"],
                is_primary=contact_data.get("is_primary", False)
            )
            self.db.add(contact)
        
        # Add source
        source = CompanySource(
            company_id=company.id,
            source_name=company.source,
            source_id=company.source_id
        )
        self.db.add(source)
        
        self.db.commit()
        self.db.refresh(company)
        logger.info(f"Company created: {company.name} ({company.company_id})")
        return company, False
    
    def update_company(self, company_id: int, update_data: Dict[str, Any]) -> Company:
        company = self.get_company(company_id)
        updatable = ["name", "city", "address", "industry_id", "website", "phone",
                     "email", "whatsapp", "rating", "review_count", "description",
                     "is_verified", "is_active"]
        for field in updatable:
            if field in update_data:
                setattr(company, field, update_data[field])
        
        # Update hash if needed
        hash_fields = ["name", "city", "country_id", "phone", "email", "website"]
        if any(f in update_data for f in hash_fields):
            company.deduplication_hash = self.company_repo.generate_deduplication_hash(
                name=company.name, city=company.city, country_id=company.country_id,
                phone=company.phone, email=company.email, website=company.website
            )
        
        self.db.commit()
        self.db.refresh(company)
        return company
    
    def delete_company(self, company_id: int, soft: bool = True) -> bool:
        return self.company_repo.delete(company_id, soft=soft)
    
    def get_stats(self) -> Dict[str, Any]:
        return self.company_repo.get_stats()
