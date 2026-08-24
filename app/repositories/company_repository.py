"""Company repository"""

from typing import Optional, List, Tuple
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_
import hashlib
import json
import uuid

from app.models.company import Company
from app.repositories.base_repository import BaseRepository


class CompanyRepository(BaseRepository[Company]):
    def __init__(self, db: Session):
        super().__init__(Company, db)
    
    def generate_company_id(self) -> str:
        return f"COMP-{uuid.uuid4().hex[:12].upper()}"
    
    def generate_deduplication_hash(
        self, name: str, city: str, country_id: int,
        phone: Optional[str] = None, email: Optional[str] = None,
        website: Optional[str] = None
    ) -> str:
        data = {
            "name": name.strip().lower(),
            "city": city.strip().lower(),
            "country_id": country_id,
            "phone": self._normalize_phone(phone) if phone else None,
            "email": email.strip().lower() if email else None,
            "website": self._normalize_website(website) if website else None,
        }
        hash_input = json.dumps(data, sort_keys=True)
        return hashlib.sha256(hash_input.encode()).hexdigest()
    
    def _normalize_phone(self, phone: str) -> str:
        return ''.join(c for c in phone if c.isdigit()) if phone else ""
    
    def _normalize_website(self, website: str) -> str:
        if not website:
            return ""
        website = website.strip().lower()
        for prefix in ['https://', 'http://', 'www.']:
            if website.startswith(prefix):
                website = website[len(prefix):]
        return website.rstrip('/')
    
    def find_duplicates(
        self, name: str, city: str, country_id: int,
        phone: Optional[str] = None, email: Optional[str] = None,
        website: Optional[str] = None, exclude_id: Optional[int] = None
    ) -> List[Company]:
        duplicates = []
        dedup_hash = self.generate_deduplication_hash(name, city, country_id, phone, email, website)
        query = self.db.query(Company).filter(
            Company.deduplication_hash == dedup_hash,
            Company.is_deleted == False
        )
        if exclude_id:
            query = query.filter(Company.id != exclude_id)
        duplicates.extend(query.all())
        
        if phone:
            normalized = self._normalize_phone(phone)
            if normalized:
                phone_query = self.db.query(Company).filter(
                    Company.phone == phone, Company.is_deleted == False
                )
                if exclude_id:
                    phone_query = phone_query.filter(Company.id != exclude_id)
                for c in phone_query.all():
                    if c not in duplicates:
                        duplicates.append(c)
        
        if email:
            email_query = self.db.query(Company).filter(
                Company.email == email.strip().lower(), Company.is_deleted == False
            )
            if exclude_id:
                email_query = email_query.filter(Company.id != exclude_id)
            for c in email_query.all():
                if c not in duplicates:
                    duplicates.append(c)
        
        return duplicates
    
    def get_with_relations(self, company_id: int) -> Optional[Company]:
        return self.db.query(Company).options(
            joinedload(Company.country),
            joinedload(Company.industry),
            joinedload(Company.contacts),
            joinedload(Company.sources)
        ).filter(Company.id == company_id, Company.is_deleted == False).first()
    
    def get_by_company_id(self, company_id: str) -> Optional[Company]:
        return self.db.query(Company).filter(
            Company.company_id == company_id, Company.is_deleted == False
        ).first()
    
    def list_companies(
        self, page: int = 1, per_page: int = 20,
        country_id: Optional[int] = None, industry_id: Optional[int] = None,
        city: Optional[str] = None, search: Optional[str] = None,
        sort_by: str = "created_at", sort_order: str = "desc"
    ) -> Tuple[List[Company], int]:
        query = self.db.query(Company).filter(Company.is_deleted == False)
        if country_id:
            query = query.filter(Company.country_id == country_id)
        if industry_id:
            query = query.filter(Company.industry_id == industry_id)
        if city:
            query = query.filter(func.lower(Company.city) == city.lower())
        if search:
            search_pattern = f"%{search.lower()}%"
            query = query.filter(
                or_(
                    func.lower(Company.name).like(search_pattern),
                    func.lower(Company.city).like(search_pattern)
                )
            )
        sort_column = getattr(Company, sort_by, Company.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        total = query.count()
        offset = (page - 1) * per_page
        items = query.offset(offset).limit(per_page).all()
        return items, total
    
    def get_stats(self) -> dict:
        from sqlalchemy import distinct
        total = self.db.query(Company).filter(Company.is_deleted == False).count()
        by_source = self.db.query(Company.source, func.count(Company.id)).filter(
            Company.is_deleted == False
        ).group_by(Company.source).all()
        return {"total": total, "by_source": dict(by_source)}
