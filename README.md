Autonomous B2B Sales Pipeline
==================================================

Smart B2B Sales Automation platform for discovering companies,
analyzing digital presence, and providing tailored solutions.

Features:
- Smart company discovery with deduplication
- Comprehensive digital analysis
- Customer scoring (0-100) with 11 factors
- Smart service matching (24 services)
- Dynamic demos with dummy data
- Estimated ROI calculation
- Smart configurable pricing
- Evidence-based personalized messages
- Mandatory human approval
- Automatic campaigns and follow-ups
- Professional proposals and client portal
- Comprehensive analytics and smart recommendations

Quick Start:
1. pip install -r requirements.txt
2. cp .env.example .env
3. alembic upgrade head
4. python scripts/seed.py
5. uvicorn app.main:app --reload

Access:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

Default Credentials:
Email: admin@b2b-pipeline.com
Password: Admin@123!

Tests:
pytest tests/ -v

Docker:
docker-compose up -d

Supported Countries: Saudi Arabia, UAE, Qatar

License: MIT