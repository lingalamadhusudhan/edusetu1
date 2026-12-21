
from datetime import date, datetime

from sqlalchemy import (
    String, Integer, Boolean, Date, DateTime,
    ForeignKey, UniqueConstraint,
    CheckConstraint, func
)

from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Mandal(Base):
    __tablename__ = "mandals"

    id: Mapped[int] = mapped_column(primary_key=True)

    district_id: Mapped[int] = mapped_column(
        ForeignKey("districts.id"), index=True
    )

    name: Mapped[str] = mapped_column(String(150))
    code: Mapped[str] = mapped_column(String(50), unique=True)

    is_active: Mapped[bool] = mapped_column(default=True)

    __table_args__ = (
        UniqueConstraint("district_id", "name"),
    )


class InstitutionDetail(Base):
    __tablename__ = "institution_details"

    id: Mapped[int] = mapped_column(primary_key=True)

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id"), unique=True
    )

    mandal_id: Mapped[int] = mapped_column(
        ForeignKey("mandals.id")
    )

    management_type: Mapped[str] = mapped_column(
        String(30)
    )

    education_level: Mapped[str] = mapped_column(
        String(30)
    )

    official_code: Mapped[str | None] = mapped_column(
        String(80), unique=True
    )

    affiliation: Mapped[str | None] = mapped_column(
        String(200)
    )

    email: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(20))

    verification_status: Mapped[str] = mapped_column(
        String(30), default="pending"
    )

    is_active: Mapped[bool] = mapped_column(default=True)

    __table_args__ = (
        CheckConstraint(
            "management_type IN "
            "('government','private','aided')"
        ),
        CheckConstraint(
            "education_level IN "
            "('school','intermediate','degree')"
        ),
        CheckConstraint(
            "verification_status IN "
            "('pending','verified','rejected')"
        ),
    )


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id"), index=True
    )

    name: Mapped[str] = mapped_column(String(150))
    code: Mapped[str] = mapped_column(String(50))

    is_active: Mapped[bool] = mapped_column(default=True)

    __table_args__ = (
        UniqueConstraint("institution_id", "code"),
    )


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True)

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id"), index=True
    )

    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id")
    )

    name: Mapped[str] = mapped_column(String(150))
    code: Mapped[str] = mapped_column(String(50))

    education_level: Mapped[str] = mapped_column(
        String(30)
    )

    duration_years: Mapped[int] = mapped_column(Integer)

    total_semesters: Mapped[int] = mapped_column(
        Integer, default=0
    )

    is_active: Mapped[bool] = mapped_column(default=True)

    __table_args__ = (
        UniqueConstraint("institution_id", "code"),
        CheckConstraint("duration_years > 0"),
        CheckConstraint("total_semesters >= 0"),
        CheckConstraint(
            "education_level IN "
            "('school','intermediate','degree')"
        ),
    )


class ClassProgram(Base):
    __tablename__ = "class_programs"

    id: Mapped[int] = mapped_column(primary_key=True)

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id"), index=True
    )

    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id"), unique=True
    )

    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id")
    )

    study_year: Mapped[int] = mapped_column(Integer)

    is_active: Mapped[bool] = mapped_column(default=True)

    __table_args__ = (
        CheckConstraint("study_year > 0"),
    )


class Admission(Base):
    __tablename__ = "admissions"

    id: Mapped[int] = mapped_column(primary_key=True)

    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id"), index=True
    )

    academic_year_id: Mapped[int] = mapped_column(
        ForeignKey("academic_years.id")
    )

    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id")
    )

    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id")
    )

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id")
    )

    application_number: Mapped[str] = mapped_column(
        String(80)
    )

    application_date: Mapped[date] = mapped_column(Date)

    status: Mapped[str] = mapped_column(
        String(30), default="pending"
    )

    is_active: Mapped[bool] = mapped_column(default=True)

    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "institution_id", "application_number"
        ),
        UniqueConstraint(
            "student_id", "academic_year_id"
        ),
        CheckConstraint(
            "status IN "
            "('pending','approved','rejected','cancelled')"
        ),
    )
