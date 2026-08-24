"""Base hunter provider interface"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class HunterResult:
    """Result from a hunter provider"""
    success: bool
    source: str
    data: List[Dict[str, Any]] = field(default_factory=list)
    total_found: int = 0
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


class BaseHunterProvider(ABC):
    """Base class for all hunter providers"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = self.__class__.__name__
    
    @abstractmethod
    def validate_config(self) -> bool:
        """Validate provider configuration"""
        pass
    
    @abstractmethod
    def harvest(
        self,
        country_code: str,
        city: Optional[str] = None,
        industry_code: Optional[str] = None,
        query: Optional[str] = None,
        limit: int = 100
    ) -> HunterResult:
        """
        Harvest companies from the source
        
        Args:
            country_code: ISO country code
            city: Optional city name
            industry_code: Optional industry code
            query: Optional search query
            limit: Maximum number of results
        
        Returns:
            HunterResult with harvested data
        """
        pass
    
    @abstractmethod
    def get_provider_info(self) -> Dict[str, Any]:
        """Get provider information"""
        pass
    
    def normalize_company_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize raw data to standard company format"""
        return {
            "name": raw_data.get("name", "").strip(),
            "city": raw_data.get("city", "").strip(),
            "address": raw_data.get("address"),
            "website": raw_data.get("website"),
            "phone": raw_data.get("phone"),
            "email": raw_data.get("email"),
            "whatsapp": raw_data.get("whatsapp"),
            "google_business_url": raw_data.get("google_business_url"),
            "facebook_url": raw_data.get("facebook_url"),
            "instagram_url": raw_data.get("instagram_url"),
            "rating": raw_data.get("rating"),
            "review_count": raw_data.get("review_count", 0),
            "description": raw_data.get("description"),
            "source": self.name,
            "source_id": raw_data.get("source_id"),
            "source_metadata": raw_data.get("source_metadata", {}),
        }
    
    def validate_company_data(self, data: Dict[str, Any]) -> bool:
        """Validate normalized company data"""
        required_fields = ["name", "city"]
        for field in required_fields:
            if not data.get(field):
                return False
        if len(data["name"]) < 2 or len(data["name"]) > 255:
            return False
        if data.get("rating") is not None:
            if data["rating"] < 0 or data["rating"] > 5:
                return False
        return True
