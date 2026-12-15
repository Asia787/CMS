# College Management System — FastAPI backend

The repository now contains a real Python REST API. It uses FastAPI, Pydantic validation, SQLAlchemy ORM and PostgreSQL when deployed. SQLite is only the local fallback.

## Run locally on Windows
From the repository root:
1. py -m venv .venv
2. .venv\Scripts\Activate.ps1
3. pip install -r backend/requirements.txt
4. uvicorn backend.main:app --reload
5. Open http://127.0.0.1:8000/docs

## Deploy with Render
1. Connect the Asia787/CMS GitHub repository to Render.
2. Choose New → Blueprint and select this repository. Render reads the root render.yaml.
3. Confirm creation of the web service and PostgreSQL database.
4. After deployment, copy the service URL (the https://...onrender.com address).
5. Open the CMS website, choose Backend → FastAPI Live API, paste that URL, and select Save & Connect.
6. Test the API/database connection, then add a sample student. The console reads and writes through FastAPI.

## Endpoints
- GET /health
- GET /api/dashboard
- GET /api/programs
- GET /api/students
- POST /api/students
- PATCH /api/students/{student_id}
- DELETE /api/students/{student_id}
- GET /api/reports/fee-outstanding

On first start the API creates the schema and inserts fictional reference departments/programs. Student writes use Pydantic validation, unique constraints and foreign keys.

## Current implementation boundary
The original CMS dashboard pages still use browser localStorage for their demo records. The new FastAPI Live API console is the separate live database-connected workflow; it is not yet a complete replacement for every old dashboard module. Authentication/JWT, server-side role permissions and a full Alembic migration workflow are not yet implemented. Do not use real student personal data until authentication and access controls are added.
