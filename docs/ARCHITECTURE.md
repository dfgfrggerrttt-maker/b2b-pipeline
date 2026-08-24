Architecture
==================================================

Layers:
1. API Layer (Endpoints + Schemas)
2. Service Layer (Business Logic)
3. Repository Layer (Data Access)
4. Provider Layer (External Services)
5. Data Layer (Database + Cache)

Design Patterns:
- Repository Pattern
- Service Layer Pattern
- Provider Pattern
- Registry Pattern

Module Structure:
app/
  main.py
  core/ - Core utilities
  database/ - Database layer
  models/ - SQLAlchemy models
  schemas/ - Pydantic schemas
  api/v1/ - API endpoints
  services/ - Business logic
  repositories/ - Data access
  providers/ - External services