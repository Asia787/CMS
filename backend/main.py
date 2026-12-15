import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .database import Base, engine, get_db, SessionLocal
from . import models
from .schemas import StudentCreate, StudentUpdate, StudentOut, DashboardSummary
app = FastAPI(title="College Management System API", version="1.0.0", description="FastAPI + SQLAlchemy + PostgreSQL backend for the CMS academic demo.")
origins = [x.strip() for x in os.getenv("FRONTEND_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000,https://asia787.github.io").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
@app.on_event("startup")
def create_tables_for_demo():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if (db.scalar(select(func.count()).select_from(models.Program)) or 0) == 0:
            cs = models.Department(name="Computer Science")
            math = models.Department(name="Mathematics")
            business = models.Department(name="Management Sciences")
            db.add_all([cs, math, business])
            db.flush()
            db.add_all([
                models.Program(name="BS Computer Science", department_id=cs.id),
                models.Program(name="BS Mathematics", department_id=math.id),
                models.Program(name="BBA", department_id=business.id),
            ])
            db.commit()
    finally:
        db.close()
@app.get("/")
def root():
    return {"message": "College Management System API is running", "docs": "/docs"}
@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "ok", "database": "connected"}
@app.get("/api/programs")
def list_programs(db: Session = Depends(get_db)):
    rows = db.execute(select(models.Program.id, models.Program.name, models.Program.department_id).order_by(models.Program.name)).all()
    return [{"id": r.id, "name": r.name, "department_id": r.department_id} for r in rows]

@app.get("/api/dashboard", response_model=DashboardSummary)
def dashboard(db: Session = Depends(get_db)):
    return DashboardSummary(students=db.scalar(select(func.count()).select_from(models.Student)) or 0, teachers=db.scalar(select(func.count()).select_from(models.Teacher)) or 0, courses=db.scalar(select(func.count()).select_from(models.Course)) or 0, invoices=db.scalar(select(func.count()).select_from(models.FeeInvoice)) or 0)
@app.get("/api/students", response_model=list[StudentOut])
def list_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.scalars(select(models.Student).order_by(models.Student.id).offset(skip).limit(min(limit, 500))).all()
@app.post("/api/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentCreate, db: Session = Depends(get_db)):
    if not db.get(models.Program, payload.program_id):
        raise HTTPException(400, "Selected program does not exist.")
    student = models.Student(**payload.model_dump())
    db.add(student)
    try:
        db.commit()
        db.refresh(student)
        return student
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Student number or email already exists.")
@app.patch("/api/students/{student_id}", response_model=StudentOut)
def update_student(student_id: int, payload: StudentUpdate, db: Session = Depends(get_db)):
    student = db.get(models.Student, student_id)
    if not student:
        raise HTTPException(404, "Student not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(student, key, value)
    try:
        db.commit()
        db.refresh(student)
        return student
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already exists or a database constraint was violated.")
@app.delete("/api/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.get(models.Student, student_id)
    if not student:
        raise HTTPException(404, "Student not found.")
    db.delete(student)
    db.commit()
@app.get("/api/reports/fee-outstanding")
def fee_outstanding(db: Session = Depends(get_db)):
    paid = select(func.coalesce(func.sum(models.Payment.amount), 0)).where(models.Payment.invoice_id == models.FeeInvoice.id).scalar_subquery()
    rows = db.execute(select(models.FeeInvoice.invoice_no, models.Student.student_no, models.Student.full_name, models.FeeInvoice.total_amount, paid.label("paid_amount"), (models.FeeInvoice.total_amount - paid).label("outstanding")).join(models.Student, models.Student.id == models.FeeInvoice.student_id).order_by(models.FeeInvoice.due_date)).all()
    return [{"invoice_no": r.invoice_no, "student_no": r.student_no, "student": r.full_name, "total": float(r.total_amount), "paid": float(r.paid_amount), "outstanding": float(r.outstanding)} for r in rows]
