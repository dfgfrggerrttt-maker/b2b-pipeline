"""Company Intelligence schemas"""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class CompanyIntelligenceResponse(BaseModel):
    id: int
    company_id: int
    has_website: bool
    has_whatsapp: bool
    has_booking: bool
    has_contact_form: bool
    has_pricing: bool
    has_services_page: bool
    has_facebook: bool
    has_instagram: bool
    has_twitter: bool
    has_linkedin: bool
    has_tiktok: bool
    has_google_business: bool
    google_rating: Optional[float] = None
    google_review_count: int = 0
    digital_score: int
    opportunity_score: int
    last_analyzed_at: Optional[datetime] = None
    snapshot_data: Optional[Dict[str, Any]] = None
    analysis_version: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
