"""Test configuration"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.session import get_db
from app.database.base import Base

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    _seed_minimal_data(db)
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    with TestClient(app) as c:
        yield c


def _seed_minimal_data(db):
    from app.models.user import User, Role
    from app.models.country import Country
    from app.models.industry import Industry
    from app.models.service import Service
    from app.models.scoring_rule import ScoringRule
    from app.models.pricing_rule import PricingRule
    from app.core.security import get_password_hash
    import json
    import uuid
    
    existing = db.query(Role).filter(Role.name == "superadmin").first()
    if not existing:
        role = Role(
            name="superadmin",
            display_name="Super Administrator",
            permissions=json.dumps(["users.create", "users.read"]),
            is_system=True
        )
        db.add(role)
    
    existing = db.query(User).filter(User.email == "admin@b2b-pipeline.com").first()
    if not existing:
        superadmin_role = db.query(Role).filter(Role.name == "superadmin").first()
        user = User(
            email="admin@b2b-pipeline.com",
            hashed_password=get_password_hash("Admin@123!"),
            full_name="System Administrator",
            is_active=True,
            is_superuser=True
        )
        if superadmin_role:
            user.roles = [superadmin_role]
        db.add(user)
    
    existing = db.query(Country).filter(Country.code == "SA").first()
    if not existing:
        country = Country(
            code="SA", name_en="Saudi Arabia", name_ar="Saudi",
            currency="SAR", phone_code="+966", timezone="Asia/Riyadh"
        )
        db.add(country)
    
    saudi = db.query(Country).filter(Country.code == "SA").first()
    existing = db.query(Industry).filter(Industry.code == "clinics").first()
    if not existing:
        industry = Industry(
            code="clinics", name_en="Clinics", name_ar="Clinics",
            country_id=saudi.id if saudi else None, priority=10
        )
        db.add(industry)
    
    existing = db.query(Service).filter(Service.code == "business_website").first()
    if not existing:
        service = Service(
            service_id=f"SVC-{uuid.uuid4().hex[:8].upper()}",
            code="business_website", name="Business Website",
            category="marketing", base_price=1299, minimum_price=799,
            maximum_price=3499, monthly_price=99,
            implementation_days=14, complexity="medium",
            priority=10, is_active=True
        )
        db.add(service)
    
    existing = db.query(ScoringRule).filter(ScoringRule.name == "default").first()
    if not existing:
        rule = ScoringRule(
            name="default", is_default=True, is_active=True,
            hot_threshold=90, warm_threshold=70, medium_threshold=40
        )
        db.add(rule)
    
    existing = db.query(PricingRule).filter(PricingRule.name == "default").first()
    if not existing:
        rule = PricingRule(
            name="default", is_default=True, is_active=True,
            hot_lead_multiplier=1.15, warm_lead_multiplier=1.0,
            medium_lead_multiplier=0.9, low_lead_multiplier=0.8,
            max_discount_percentage=30.0, min_price_percentage=50.0
        )
        db.add(rule)
    
    db.commit()
