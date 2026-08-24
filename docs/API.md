API Documentation
==================================================

Base URL: http://localhost:8000/api/v1

Authentication:
POST /auth/login
{"email": "admin@b2b-pipeline.com", "password": "Admin@123!"}

Use Token:
Authorization: Bearer <token>

Main Endpoints:
- POST /auth/login
- GET /auth/me
- GET /companies
- POST /companies
- GET /leads
- POST /leads
- POST /leads/{id}/process
- GET /demos
- POST /demos
- GET /demos/public/{token}
- GET /proposals
- POST /proposals
- POST /proposals/{id}/send
- GET /clients
- POST /clients
- POST /clients/{lead_id}/convert
- GET /analytics/dashboard
- GET /analytics/kpis

Rate Limits:
- Auth: 5/minute
- Read: 100/minute
- Write: 30/minute