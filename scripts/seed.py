#!/usr/bin/env python3
"""Database seed script"""

from app.database.session import SessionLocal
from app.models.user import User, Role
from app.models.country import Country
from app.models.industry import Industry
from app.models.service import Service
from app.models.scoring_rule import ScoringRule
from app.models.pricing_rule import PricingRule
from app.core.security import get_password_hash
import json
import uuid


def seed_roles(db):
    roles = [{
        "name": "superadmin",
        "display_name": "Super Administrator",
        "permissions": json.dumps([
            "users.create", "users.read", "users.update", "users.delete",
            "companies.create", "companies.read", "companies.update",
            "leads.create", "leads.read", "leads.update",
            "demos.create", "demos.read",
            "proposals.create", "proposals.read"
        ]),
        "is_system": True
    }]
    for role_data in roles:
        existing = db.query(Role).filter(Role.name == role_data["name"]).first()
        if not existing:
            db.add(Role(**role_data))
    db.commit()


def seed_superadmin(db):
    existing = db.query(User).filter(User.email == "admin@b2b-pipeline.com").first()
    if not existing:
        superadmin_role = db.query(Role).filter(Role.name == "superadmin").first()
        user = User(
            email="admin@b2b-pipeline.com",
            hashed_password=get_password_hash("Admin@123!"),
            full_name="System Administrator",
            is_active=True, is_superuser=True
        )
        if superadmin_role:
            user.roles = [superadmin_role]
        db.add(user)
        db.commit()


def seed_countries(db):
    countries = [
        {"code": "SA", "name_en": "Saudi Arabia", "name_ar": "Saudi", "currency": "SAR", "phone_code": "+966", "timezone": "Asia/Riyadh"},
        {"code": "AE", "name_en": "UAE", "name_ar": "UAE", "currency": "AED", "phone_code": "+971", "timezone": "Asia/Dubai"},
        {"code": "QA", "name_en": "Qatar", "name_ar": "Qatar", "currency": "QAR", "phone_code": "+974", "timezone": "Asia/Qatar"},
    ]
    for country_data in countries:
        existing = db.query(Country).filter(Country.code == country_data["code"]).first()
        if not existing:
            db.add(Country(**country_data))
    db.commit()


def seed_industries(db):
    saudi = db.query(Country).filter(Country.code == "SA").first()
    industries = [
        {"code": "restaurants", "name_en": "Restaurants", "name_ar": "Restaurants", "country_id": saudi.id if saudi else None, "priority": 10},
        {"code": "clinics", "name_en": "Clinics", "name_ar": "Clinics", "country_id": saudi.id if saudi else None, "priority": 10},
        {"code": "dental_clinics", "name_en": "Dental Clinics", "name_ar": "Dental", "country_id": saudi.id if saudi else None, "priority": 10},
        {"code": "salons", "name_en": "Salons", "name_ar": "Salons", "country_id": saudi.id if saudi else None, "priority": 9},
        {"code": "real_estate", "name_en": "Real Estate", "name_ar": "Real Estate", "country_id": saudi.id if saudi else None, "priority": 9},
    ]
    for industry_data in industries:
        existing = db.query(Industry).filter(Industry.code == industry_data["code"]).first()
        if not existing:
            db.add(Industry(**industry_data))
    db.commit()


def seed_services(db):
    services = [
        {"code": "business_website", "name": "Business Website", "category": "marketing", "base_price": 1299, "minimum_price": 799, "maximum_price": 3499, "monthly_price": 99, "implementation_days": 14, "complexity": "medium"},
        {"code": "automated_booking", "name": "Automated Booking", "category": "operations", "base_price": 899, "minimum_price": 599, "maximum_price": 2299, "monthly_price": 89, "implementation_days": 10, "complexity": "medium"},
        {"code": "whatsapp_ai_assistant", "name": "WhatsApp AI Assistant", "category": "customer_service", "base_price": 799, "minimum_price": 499, "maximum_price": 1999, "monthly_price": 99, "implementation_days": 10, "complexity": "medium"},
        {"code": "google_review_automation", "name": "Google Review Automation", "category": "marketing", "base_price": 399, "minimum_price": 249, "maximum_price": 999, "monthly_price": 49, "implementation_days": 5, "complexity": "low"},
        {"code": "crm", "name": "CRM System", "category": "sales", "base_price": 1499, "minimum_price": 999, "maximum_price": 3999, "monthly_price": 149, "implementation_days": 14, "complexity": "high"},
    ]
    for service_data in services:
        existing = db.query(Service).filter(Service.code == service_data["code"]).first()
        if not existing:
            service = Service(
                service_id=f"SVC-{uuid.uuid4().hex[:8].upper()}",
                **service_data,
                is_active=True
            )
            db.add(service)
    db.commit()


def seed_scoring_rule(db):
    existing = db.query(ScoringRule).filter(ScoringRule.name == "default").first()
    if not existing:
        rule = ScoringRule(
            name="default", is_default=True, is_active=True,
            hot_threshold=90, warm_threshold=70, medium_threshold=40
        )
        db.add(rule)
        db.commit()


def seed_pricing_rule(db):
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


def main():
    print("=" * 70)
    print("Database Seeding")
    print("=" * 70)
    
    db = SessionLocal()
    try:
        print("Seeding roles...")
        seed_roles(db)
        print("Seeding superadmin...")
        seed_superadmin(db)
        print("Seeding countries...")
        seed_countries(db)
        print("Seeding industries...")
        seed_industries(db)
        print("Seeding services...")
        seed_services(db)
        print("Seeding scoring rule...")
        seed_scoring_rule(db)
        print("Seeding pricing rule...")
        seed_pricing_rule(db)
        
        print()
        print("=" * 70)
        print("Database seeding completed!")
        print("=" * 70)
        print()
        print("Default credentials:")
        print("   Email: admin@b2b-pipeline.com")
        print("   Password: Admin@123!")
        print()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
