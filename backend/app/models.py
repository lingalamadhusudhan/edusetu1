
from datetime import date, datetime

from sqlalchemy import (
    String,
    Integer,
    Date,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class RecordMixin:
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# 1. District
class District(RecordMixin, Base):
    __tablename__ = "districts"

    name: Mapped[str] = mapped_column(
        String(100), unique=True
    )

    state: Mapped[str] = mapped_column(
        String(100), default="Andhra Pradesh"
    )


# 2. School / College
class Institution(RecordMixin, Base):
    __tablename__ = "institutions"

    name: Mapped[str] = mapped_column(String(200))

    code: Mapped[str] = mapped_column(
        String(50), unique=True
    )

    institution_type: Mapped[str] = mapped_column(
        String(30)
    )

    district_id: Mapped[int] = mapped_column(
        ForeignKey("districts.id")
    )

    address: Mapped[str] = mapped_column(String(500))

    email: Mapped[str | None] = mapped_column(
        String(255)
    )

    phone: Mapped[str | None] = mapped_column(
        String(20)
    )

    __table_args__ = (
        CheckConstraint(
            "institution_type IN "
            "('school', 'intermediate', 'degree')"
        ),
    )


# 3. Academic Year
class AcademicYear(RecordMixin, Base):
    __tablename__ = "academic_years"

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id")
    )

    name: Mapped[str] = mapped_column(String(30))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)

    __table_args__ = (
        UniqueConstraint("institution_id", "name"),
        CheckConstraint("end_date >= start_date"),
    )


# 4. Class / Course
class Classroom(RecordMixin, Base):
    __tablename__ = "classrooms"

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id")
    )

    academic_year_id: Mapped[int] = mapped_column(
        ForeignKey("academic_years.id")
    )

    name: Mapped[str] = mapped_column(String(100))
    section: Mapped[str] = mapped_column(String(30))

    department: Mapped[str | None] = mapped_column(
        String(100)
    )

    __table_args__ = (
        UniqueConstraint(
            "institution_id",
            "academic_year_id",
            "name",
            "section"
        ),
    )


# 5. Semester
class Semester(RecordMixin, Base):
    __tablename__ = "semesters"

    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id")
    )

    number: Mapped[int] = mapped_column(Integer)
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)

    __table_args__ = (
        UniqueConstraint("classroom_id", "number"),
        CheckConstraint("number > 0"),
        CheckConstraint("end_date >= start_date"),
    )


# 6. Student
class Student(RecordMixin, Base):
    __tablename__ = "students"

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id")
    )

    admission_number: Mapped[str] = mapped_column(
        String(50)
    )

    full_name: Mapped[str] = mapped_column(String(150))
    date_of_birth: Mapped[date] = mapped_column(Date)

    email: Mapped[str | None] = mapped_column(
        String(255)
    )

    __table_args__ = (
        UniqueConstraint(
            "institution_id",
            "admission_number"
        ),
    )


# 7. Teacher / Lecturer
class Teacher(RecordMixin, Base):
    __tablename__ = "teachers"

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id")
    )

    employee_code: Mapped[str] = mapped_column(
        String(50)
    )

    full_name: Mapped[str] = mapped_column(String(150))
    email: Mapped[str] = mapped_column(String(255))

    qualification: Mapped[str | None] = mapped_column(
        String(150)
    )

    designation: Mapped[str] = mapped_column(
        String(100)
    )

    __table_args__ = (
        UniqueConstraint(
            "institution_id",
            "employee_code"
        ),
    )


# 8. Parent / Guardian
class Parent(RecordMixin, Base):
    __tablename__ = "parents"

    full_name: Mapped[str] = mapped_column(String(150))
    phone: Mapped[str] = mapped_column(String(20))

    email: Mapped[str | None] = mapped_column(
        String(255)
    )


# 9. Student-Parent Mapping
class StudentParent(RecordMixin, Base):
    __tablename__ = "student_parents"

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id")
    )

    parent_id: Mapped[int] = mapped_column(
        ForeignKey("parents.id")
    )

    relationship_type: Mapped[str] = mapped_column(
        String(30)
    )

    __table_args__ = (
        UniqueConstraint("student_id", "parent_id"),
    )


# 10. Subject
class Subject(RecordMixin, Base):
    __tablename__ = "subjects"

    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id")
    )

    semester_id: Mapped[int | None] = mapped_column(
        ForeignKey("semesters.id")
    )

    teacher_id: Mapped[int | None] = mapped_column(
        ForeignKey("teachers.id")
    )

    name: Mapped[str] = mapped_column(String(100))
    code: Mapped[str] = mapped_column(String(50))


# 11. Enrollment
class Enrollment(RecordMixin, Base):
    __tablename__ = "enrollments"

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id")
    )

    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id")
    )

    semester_id: Mapped[int | None] = mapped_column(
        ForeignKey("semesters.id")
    )

    roll_number: Mapped[str] = mapped_column(
        String(30)
    )

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "classroom_id"
        ),
    )


# 12. Attendance
class Attendance(RecordMixin, Base):
    __tablename__ = "attendance"

    enrollment_id: Mapped[int] = mapped_column(
        ForeignKey("enrollments.id")
    )

    attendance_date: Mapped[date] = mapped_column(Date)

    status: Mapped[str] = mapped_column(String(20))

    remarks: Mapped[str | None] = mapped_column(
        String(250)
    )

    __table_args__ = (
        UniqueConstraint(
            "enrollment_id",
            "attendance_date"
        ),
        CheckConstraint(
            "status IN "
            "('present', 'absent', 'late', 'leave')"
        ),
    )
