from datetime import date
from pydantic import BaseModel, ConfigDict, EmailStr, Field
class StudentCreate(BaseModel):
    student_no: str = Field(min_length=2, max_length=40)
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    phone: str | None = None
    program_id: int = Field(gt=0)
    semester_no: int = Field(ge=1, le=8)
    status: str = "Active"
    admission_date: date
class StudentUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)
    email: EmailStr | None = None
    phone: str | None = None
    program_id: int | None = Field(default=None, gt=0)
    semester_no: int | None = Field(default=None, ge=1, le=8)
    status: str | None = None
class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    student_no: str
    full_name: str
    email: str
    phone: str | None
    program_id: int
    semester_no: int
    status: str
    admission_date: date
class DashboardSummary(BaseModel):
    students: int
    teachers: int
    courses: int
    invoices: int
