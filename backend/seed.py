from datetime import date, timedelta
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from . import models


def seed_demo_data(db: Session) -> None:
    """Insert a realistic, clearly fictional CMS dataset once into an empty database."""
    if (db.scalar(select(func.count()).select_from(models.Student)) or 0) > 0:
        return

    departments = {}
    for name in ["Computer Science", "Mathematics", "Management Sciences"]:
        item = db.scalar(select(models.Department).where(models.Department.name == name))
        if item is None:
            item = models.Department(name=name)
            db.add(item)
            db.flush()
        departments[name] = item

    programs = {}
    for name, dep in [
        ("BS Computer Science", "Computer Science"),
        ("BS Mathematics", "Mathematics"),
        ("BBA", "Management Sciences"),
        ("BS Software Engineering", "Computer Science"),
    ]:
        item = db.scalar(select(models.Program).where(models.Program.name == name))
        if item is None:
            item = models.Program(name=name, department_id=departments[dep].id)
            db.add(item)
            db.flush()
        programs[name] = item

    teachers = [
        models.Teacher(full_name="Dr. Imran Javaid", email="imran.javaid@example.edu", department_id=departments["Computer Science"].id),
        models.Teacher(full_name="Ms. Hina Aslam", email="hina.aslam@example.edu", department_id=departments["Computer Science"].id),
        models.Teacher(full_name="Mr. Bilal Ahmad", email="bilal.ahmad@example.edu", department_id=departments["Management Sciences"].id),
        models.Teacher(full_name="Dr. Tariq Mehmood", email="tariq.mehmood@example.edu", department_id=departments["Mathematics"].id),
        models.Teacher(full_name="Dr. Sadia Karim", email="sadia.karim@example.edu", department_id=departments["Management Sciences"].id),
    ]
    db.add_all(teachers)
    db.flush()

    courses = [
        models.Course(code="COMP-351", title="Database Management Systems", credit_hours=3, department_id=departments["Computer Science"].id, teacher_id=teachers[0].id),
        models.Course(code="COMP-101", title="Programming Fundamentals", credit_hours=4, department_id=departments["Computer Science"].id, teacher_id=teachers[1].id),
        models.Course(code="MGT-201", title="Principles of Management", credit_hours=3, department_id=departments["Management Sciences"].id, teacher_id=teachers[2].id),
        models.Course(code="MATH-110", title="Calculus I", credit_hours=3, department_id=departments["Mathematics"].id, teacher_id=teachers[3].id),
        models.Course(code="COMP-220", title="Data Structures", credit_hours=3, department_id=departments["Computer Science"].id, teacher_id=teachers[1].id),
        models.Course(code="MGT-310", title="Marketing Management", credit_hours=3, department_id=departments["Management Sciences"].id, teacher_id=teachers[4].id),
    ]
    db.add_all(courses)
    db.flush()

    sessions = [
        models.AcademicSession(name="2025-26", starts_on=date(2025, 9, 1), ends_on=date(2026, 6, 30)),
        models.AcademicSession(name="2026-27", starts_on=date(2026, 9, 1), ends_on=date(2027, 6, 30)),
    ]
    db.add_all(sessions)
    db.flush()

    student_specs = [
        ("BSM5-25-13", "Asia Younus", "asia.younus@example.edu", "0300-1110001", "BS Mathematics", 5),
        ("BSM5-25-14", "Ali Raza", "ali.raza@example.edu", "0300-1110002", "BS Mathematics", 5),
        ("BBA3-25-02", "Fatima Noor", "fatima.noor@example.edu", "0300-1110003", "BBA", 3),
        ("BSM5-25-15", "Usman Tariq", "usman.tariq@example.edu", "0300-1110004", "BS Mathematics", 5),
        ("BSM5-25-16", "Zainab Malik", "zainab.malik@example.edu", "0300-1110005", "BS Mathematics", 5),
        ("BBA3-25-03", "Hamza Sheikh", "hamza.sheikh@example.edu", "0300-1110006", "BBA", 3),
        ("BBA3-25-04", "Maryam Iqbal", "maryam.iqbal@example.edu", "0300-1110007", "BBA", 3),
        ("BSCS3-26-01", "Saad Khan", "saad.khan@example.edu", "0300-1110008", "BS Computer Science", 3),
    ]
    students = []
    for index, (number, name, email, phone, program, semester) in enumerate(student_specs):
        student = models.Student(
            student_no=number, full_name=name, email=email, phone=phone,
            program_id=programs[program].id, semester_no=semester,
            status="Active", admission_date=date(2025, 9, 1) + timedelta(days=index * 3),
        )
        db.add(student)
        students.append(student)
    db.flush()

    guardians = [
        models.Guardian(full_name="Younus Ahmed", phone="0300-2220001"),
        models.Guardian(full_name="Rubina Raza", phone="0300-2220002"),
        models.Guardian(full_name="Noor Muhammad", phone="0300-2220003"),
        models.Guardian(full_name="Iqbal Hussain", phone="0300-2220004"),
    ]
    db.add_all(guardians)
    db.flush()
    for index, student in enumerate(students):
        guardian = guardians[index % len(guardians)]
        db.add(models.StudentGuardian(student_id=student.id, guardian_id=guardian.id, relationship_type="Father"))

    course_by_code = {c.code: c for c in courses}
    course_sets = {
        "BS Mathematics": ["MATH-110", "COMP-101"],
        "BBA": ["MGT-201", "MGT-310"],
        "BS Computer Science": ["COMP-351", "COMP-101", "COMP-220"],
    }
    enrollments = []
    for student in students:
        for code in course_sets[student_specs[students.index(student)][4]]:
            enrollment = models.Enrollment(student_id=student.id, course_id=course_by_code[code].id, session_id=sessions[1].id)
            db.add(enrollment)
            enrollments.append(enrollment)
    db.flush()

    assessments = []
    for course in courses:
        for title, maximum in [("Midterm", 30), ("Assignment", 20), ("Final Examination", 50)]:
            assessment = models.Assessment(course_id=course.id, title=title, max_marks=maximum)
            db.add(assessment)
            assessments.append((assessment, maximum))
    db.flush()

    for enrollment in enrollments:
        for assessment, maximum in assessments:
            if assessment.course_id == enrollment.course_id:
                obtained = round(maximum * (0.62 + ((enrollment.id + assessment.id) % 25) / 100), 2)
                db.add(models.AssessmentResult(assessment_id=assessment.id, student_id=enrollment.student_id, marks_obtained=obtained))

        for day_offset in range(5):
            attendance_date = date(2026, 10, 5) + timedelta(days=day_offset * 7)
            status = "Absent" if (enrollment.id + day_offset) % 11 == 0 else "Present"
            db.add(models.Attendance(enrollment_id=enrollment.id, attendance_date=attendance_date, status=status))

    tuition = {"BS Mathematics": 60000, "BBA": 70000, "BS Computer Science": 85000}
    for index, student in enumerate(students):
        program_name = student_specs[index][4]
        total = tuition[program_name] + 5000 + 3000
        invoice = models.FeeInvoice(
            student_id=student.id,
            invoice_no=f"CMS-2026-{index + 1:04d}",
            total_amount=total,
            due_date=date(2026, 10, 15),
        )
        db.add(invoice)
        db.flush()
        paid = [50000, total, 0, total, 30000, total, 0, total][index]
        if paid:
            db.add(models.Payment(
                invoice_id=invoice.id,
                amount=min(paid, total),
                paid_on=date(2026, 10, 20),
                reference=f"DEMO-PAY-{index + 1:04d}",
            ))

    db.commit()
