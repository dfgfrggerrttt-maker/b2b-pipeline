#!/bin/bash
echo "Starting Development Server"

if [ ! -d "venv" ]; then
    python -m venv venv
fi

source venv/bin/activate
pip install -r requirements.txt

if [ ! -f ".env" ]; then
    cp .env.example .env
fi

if [ ! -f "b2b_pipeline.db" ]; then
    alembic upgrade head
    python scripts/seed.py
fi

echo ""
echo "API: http://localhost:8000"
echo "Docs: http://localhost:8000/docs"
echo ""
echo "Default credentials:"
echo "   Email: admin@b2b-pipeline.com"
echo "   Password: Admin@123!"

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000