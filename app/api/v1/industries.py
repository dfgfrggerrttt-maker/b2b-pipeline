"""Industries endpoints"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database.session import get_db
from app.schemas.industry import IndustryResponse
from app.repositories.industry_repository import IndustryRepository
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/industries", tags=["Industries"])


@router.get("", response_model=List[IndustryResponse])
def list_industries(
    country_id: Optional[int] = None,
    include_inactive: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all industries"""
    repo = IndustryRepository(db)
    if country_id:
        return repo.get_by_country(country_id)
    if include_inactive:
        return repo.get_all(skip=0, limit=1000)
    return repo.get_all_active()
