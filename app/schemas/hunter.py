"""Hunter schemas"""

from pydantic import BaseModel
from typing import List, Dict, Any


class ManualImportRequest(BaseModel):
    source_name: str = "manual"
    country_code: str
    companies: List[Dict[str, Any]]
    skip_duplicates: bool = True
    update_existing: bool = False


class ManualImportResponse(BaseModel):
    total_received: int
    created: int
    updated: int
    skipped_duplicates: int
    failed: int
    errors: List[Dict[str, Any]] = []
    company_ids: List[str] = []


class DeduplicationCheckRequest(BaseModel):
    name: str
    city: str
    country_id: int
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None


class DeduplicationCheckResponse(BaseModel):
    is_duplicate: bool
    duplicates: List[Dict[str, Any]] = []
    similarity_score: float = 0.0
