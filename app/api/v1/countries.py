"""Countries endpoints"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.schemas.country import CountryResponse
from app.repositories.country_repository import CountryRepository
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/countries", tags=["Countries"])


@router.get("", response_model=List[CountryResponse])
def list_countries(
    include_inactive: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all countries"""
    repo = CountryRepository(db)
    if include_inactive:
        return repo.get_all(skip=0, limit=1000)
    return repo.get_all_active()


@router.get("/{country_id}", response_model=CountryResponse)
def get_country(
    country_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get country by ID"""
    repo = CountryRepository(db)
    from app.core.exceptions import NotFoundException
    country = repo.get(country_id)
    if not country:
        raise NotFoundException("Country", str(country_id))
    return country
