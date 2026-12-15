import os
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, String, Integer, Date, DateTime, ForeignKey, Numeric, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker, Session

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./cms_demo.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    roll_no: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(120), unique=True)
    department: Mapped[Optional[str]] = mapped_column(String(80))
    semester: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(20), default="Active")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class Course(Base):
    __tablename__ = "courses"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    credit_hours: Mapped[int] = mapped_column(Integer, default=3)

class Enrollment(Base):
    __tablename__ = "enrollments"
    __table_args__ = (UniqueConstraint("student_id", "course_id", "session", name="uq_enrollment"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), nullable=False)
    session: Mapped[str] = mapped_column(String(30), nullable=False)
    enrolled_on: Mapped[date] = mapped_column(Date, default=date.today)

class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (UniqueConstraint("student_id", "course_id", "attendance_date", name="uq_attendance"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), nullable=False)
    attendance_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(12), nullable=False)

class FeePayment(Base):
    __tablename__ = "fee_payments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10,2), nullable=False)
    paid_on: Mapped[date] = mapped_column(Date, default=date.today)
    reference: Mapped[Optional[str]] = mapped_column(String(60))

Base.metadata.create_all(bind=engine)

app = FastAPI(title="College Management System API", version="1.0.0",
              description="FastAPI + SQLAlchemy + PostgreSQL backend for the CMS DBMS project.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False,
                   allow_methods=["*"], allow_headers=["*"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class StudentIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    roll_no: str = Field(min_length=1, max_length=30)
    email: Optional[str] = None
    department: Optional[str] = None
    semester: int = Field(default=1, ge=1, le=12)
    status: str = "Active"

class StudentOut(StudentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class CourseIn(BaseModel):
    code: str = Field(min_length=2, max_length=20)
    title: str = Field(min_length=2, max_length=120)
    credit_hours: int = Field(default=3, ge=1, le=6)

class CourseOut(CourseIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class EnrollmentIn(BaseModel):
    student_id: int
    course_id: int
    session: str = Field(min_length=2, max_length=30)

class AttendanceIn(BaseModel):
    student_id: int
    course_id: int
    attendance_date: date
    status: str = Field(pattern="^(Present|Absent|Late)$")

class PaymentIn(BaseModel):
    student_id: int
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    paid_on: date = Field(default_factory=date.today)
    reference: Optional[str] = None

@app.get("/")
def root():
    return {"message": "College Management System API is running", "docs": "/docs", "health": "/health"}

@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(func.count().select())
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database connection failed") from exc

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return {
        "students": db.query(Student).count(),
        "courses": db.query(Course).count(),
        "enrollments": db.query(Enrollment).count(),
        "attendance_records": db.query(Attendance).count(),
        "fee_payments": db.query(FeePayment).count(),
        "total_fees_received": float(db.query(func.coalesce(func.sum(FeePayment.amount), 0)).scalar() or 0)
    }

@app.get("/api/students", response_model=list[StudentOut])
def list_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Student).order_by(Student.id.desc()).offset(skip).limit(min(limit, 500)).all()

@app.post("/api/students", response_model=StudentOut, status_code=201)
def create_student(payload: StudentIn, db: Session = Depends(get_db)):
    if db.query(Student).filter((Student.roll_no == payload.roll_no) | (Student.email == payload.email)).first():
        raise HTTPException(status_code=409, detail="Roll number or email already exists")
    row = Student(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

@app.get("/api/students/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    row = db.get(Student, student_id)
    if not row:
        raise HTTPException(status_code=404, detail="Student not found")
    return row

@app.put("/api/students/{student_id}", response_model=StudentOut)
def update_student(student_id: int, payload: StudentIn, db: Session = Depends(get_db)):
    row = db.get(Student, student_id)
    if not row:
        raise HTTPException(status_code=404, detail="Student not found")
    for key, value in payload.model_dump().items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return row

@app.delete("/api/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    row = db.get(Student, student_id)
    if not row:
        raise HTTPException(status_code=404, detail="Student not found")
    db.delete(row)
    db.commit()
    return {"message": "Student deleted"}

@app.get("/api/courses", response_model=list[CourseOut])
def list_courses(db: Session = Depends(get_db)):
    return db.query(Course).order_by(Course.code).all()

@app.post("/api/courses", response_model=CourseOut, status_code=201)
def create_course(payload: CourseIn, db: Session = Depends(get_db)):
    if db.query(Course).filter(Course.code == payload.code).first():
        raise HTTPException(status_code=409, detail="Course code already exists")
    row = Course(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

@app.post("/api/enrollments", status_code=201)
def create_enrollment(payload: EnrollmentIn, db: Session = Depends(get_db)):
    if not db.get(Student, payload.student_id) or not db.get(Course, payload.course_id):
        raise HTTPException(status_code=404, detail="Student or course not found")
    row = Enrollment(**payload.model_dump())
    db.add(row)
    try:
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="This enrollment already exists") from exc
    db.refresh(row)
    return {"id": row.id, "student_id": row.student_id, "course_id": row.course_id, "session": row.session}

@app.post("/api/attendance", status_code=201)
def record_attendance(payload: AttendanceIn, db: Session = Depends(get_db)):
    if not db.get(Student, payload.student_id) or not db.get(Course, payload.course_id):
        raise HTTPException(status_code=404, detail="Student or course not found")
    row = Attendance(**payload.model_dump())
    db.add(row)
    try:
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Attendance already recorded for this student, course and date") from exc
    return {"message": "Attendance saved", "id": row.id}

@app.post("/api/payments", status_code=201)
def record_payment(payload: PaymentIn, db: Session = Depends(get_db)):
    if not db.get(Student, payload.student_id):
        raise HTTPException(status_code=404, detail="Student not found")
    row = FeePayment(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"message": "Payment saved", "id": row.id, "amount": float(row.amount)}

@app.get("/api/reports/attendance")
def attendance_report(db: Session = Depends(get_db)):
    rows = db.query(Attendance.status, func.count(Attendance.id)).group_by(Attendance.status).all()
    return [{"status": status, "records": count} for status, count in rows]

@app.get("/api/reports/fees")
def fees_report(db: Session = Depends(get_db)):
    rows = db.query(Student.id, Student.full_name, func.coalesce(func.sum(FeePayment.amount), 0).label("paid")).outerjoin(FeePayment).group_by(Student.id, Student.full_name).order_by(Student.full_name).all()
    return [{"student_id": sid, "student": name, "paid": float(paid)} for sid, name, paid in rows]

@app.get("/api/db/schema")
def schema():
    return {"tables": ["students", "courses", "enrollments", "attendance", "fee_payments"],
            "relationships": ["enrollments.student_id -> students.id", "enrollments.course_id -> courses.id",
                              "attendance.student_id -> students.id", "attendance.course_id -> courses.id",
                              "fee_payments.student_id -> students.id"]}
