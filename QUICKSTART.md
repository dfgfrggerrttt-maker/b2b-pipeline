Quick Start Guide
==================================================

Fastest Way:
python setup_all.py

Manual Setup:
cd autonomous-b2b-pipeline
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python scripts/seed.py
uvicorn app.main:app --reload

Access:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs

Login:
Email: admin@b2b-pipeline.com
Password: Admin@123!

Tests:
pytest tests/ -v