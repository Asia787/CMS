# College Management System — FastAPI backend

This folder contains the actual Python API source, not a JavaScript simulation.

## Stack
- FastAPI REST API
- Pydantic request/response validation
- SQLAlchemy ORM
- PostgreSQL in deployment (SQLite only as a local fallback when DATABASE_URL is unset)
- Alembic dependency included for schema migrations

## Run locally (Windows PowerShell)
1. Open a terminal in the repository root.
2. Create and activate a virtual environment:
   py -m venv .venv
   .venv\Scripts\Activate.ps1
3. Install packages:
   pip install -r backend/requirements.txt
4. Start locally (SQLite fallback):
   uvicorn backend.main:app --reload
5. Open http://127.0.0.1:8000/docs for interactive Swagger API testing.

## PostgreSQL deployment
Set DATABASE_URL to a PostgreSQL connection string and FRONTEND_ORIGINS to the exact deployed frontend origin(s), comma-separated. The API /health route checks database connectivity.

## Endpoints
- GET /health
- GET /api/dashboard
- GET /api/students
- POST /api/students
- PATCH /api/students/{student_id}
- DELETE /api/students/{student_id}
- GET /api/reports/fee-outstanding

Student endpoints perform real database reads and writes with Pydantic validation and database constraints. A valid program_id must exist before a student can be created.

## Deployment status
The existing GitHub Pages frontend is static HTML/JavaScript and cannot host Python. This backend source is now in the repository, but it becomes a live API only after deployment to a Python-capable host and configuration of DATABASE_URL. The current frontend localStorage demo is not automatically migrated by adding these files. Authentication/JWT and server-side role enforcement are still required before using real student records.
