"""API v1 router"""

from fastapi import APIRouter

from app.api.v1 import (
    auth, health, users, roles, audit_logs, dashboard, settings,
    countries, industries, companies, hunter,
    company_intelligence, digital_audits, opportunities,
    services, leads, lead_scoring, scoring_rules,
    demos, pricing, roi,
    message_templates, messages, campaigns, followups, compliance,
    proposals, clients, client_portal,
    analytics, market_intelligence
)

api_router = APIRouter()

# Phase 1 & 2
api_router.include_router(auth.router)
api_router.include_router(health.router)
api_router.include_router(users.router)
api_router.include_router(roles.router)
api_router.include_router(audit_logs.router)
api_router.include_router(dashboard.router)
api_router.include_router(settings.router)

# Phase 3
api_router.include_router(countries.router)
api_router.include_router(industries.router)
api_router.include_router(companies.router)
api_router.include_router(hunter.router)

# Phase 4
api_router.include_router(company_intelligence.router)
api_router.include_router(digital_audits.router)
api_router.include_router(opportunities.router)

# Phase 5
api_router.include_router(services.router)
api_router.include_router(leads.router)
api_router.include_router(lead_scoring.router)
api_router.include_router(scoring_rules.router)

# Phase 6
api_router.include_router(demos.router)
api_router.include_router(pricing.router)
api_router.include_router(roi.router)

# Phase 7
api_router.include_router(message_templates.router)
api_router.include_router(messages.router)
api_router.include_router(campaigns.router)
api_router.include_router(followups.router)
api_router.include_router(compliance.router)

# Phase 8
api_router.include_router(proposals.router)
api_router.include_router(clients.router)
api_router.include_router(client_portal.router)

# Phase 9
api_router.include_router(analytics.router)
api_router.include_router(market_intelligence.router)
