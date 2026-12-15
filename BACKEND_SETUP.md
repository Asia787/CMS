# College Management System — FastAPI Backend

This folder/repository backend adds a real Python API using **FastAPI + SQLAlchemy + PostgreSQL**.

## API features
- Health and database connection check: `GET /health`
- Dashboard totals: `GET /api/dashboard`
- Student CRUD: `GET/POST /api/students`, `GET/PUT/DELETE /api/students/{id}`
- Courses: `GET/POST /api/courses`
- Enrollment: `POST /api/enrollments`
- Attendance: `POST /api/attendance`
- Fee payments: `POST /api/payments`
- Reports: `GET /api/reports/attendance`, `GET /api/reports/fees`
- Schema relationships: `GET /api/db/schema`
- Interactive Swagger documentation: `/docs`

## Run locally (Windows)
1. Install Python 3.10 or newer.
2. Open Command Prompt in this repository.
3. Run:
   ```bat
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```
4. Open http://127.0.0.1:8000/docs

If DATABASE_URL is not configured, a local SQLite file is used for development. For production, set DATABASE_URL to your PostgreSQL connection string.

## Deploy API to Render
1. Push this repository to GitHub (the included `render.yaml` describes a Render web service and PostgreSQL database).
2. In Render, choose **New → Blueprint**, select this repository, and approve the web service + database.
3. After deployment, open the service URL ending in `/docs` and test `/health`.
4. Copy the deployed API base URL. The static GitHub Pages frontend must then be configured to call that URL using fetch().

## Important deployment note
GitHub Pages hosts static HTML/CSS/JavaScript only; it does not run Python processes. Therefore this FastAPI service must be deployed separately. The existing frontend currently runs its browser demo/localStorage workflow. This backend is now included in the repository, but it is **not live-connected to the frontend** until the API is deployed and its public URL is configured in the frontend. Do not present the frontend demo as already using PostgreSQL.

## DBMS design
Primary keys: students.id, courses.id, enrollments.id, attendance.id, fee_payments.id.
Foreign keys: enrollments.student_id/course_id, attendance.student_id/course_id, fee_payments.student_id.
Unique constraints prevent duplicate roll numbers, course codes, same student-course-session enrollment, and duplicate attendance on a date.
