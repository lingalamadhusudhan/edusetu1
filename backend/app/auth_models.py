
from datetime import datetime

from sqlalchemy import (
    String, Integer, Boolean, DateTime,
    ForeignKey, UniqueConstraint,
    CheckConstraint, func
)

from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    full_name: Mapped[str] = mapped_column(String(150))

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True
    )

    password_hash: Mapped[str] = mapped_column(String(500))

    role: Mapped[str] = mapped_column(String(30))

    institution_id: Mapped[int | None] = mapped_column(
        ForeignKey("institutions.id")
    )

    teacher_id: Mapped[int | None] = mapped_column(
        ForeignKey("teachers.id"), unique=True
    )

    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("parents.id"), unique=True
    )

    student_id: Mapped[int | None] = mapped_column(
        ForeignKey("students.id"), unique=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    token_version: Mapped[int] = mapped_column(
        Integer, default=0
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "role IN ('platform_admin', "
            "'government_officer', 'institution_admin', "
            "'teacher', 'parent', 'student')"
        ),
    )


class RefreshSession(Base):
    __tablename__ = "refresh_sessions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), index=True
    )

    token_hash: Mapped[str] = mapped_column(
        String(64), unique=True, index=True
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    revoked: Mapped[bool] = mapped_column(
        Boolean, default=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class LoginAuditLog(Base):
    __tablename__ = "login_audit_logs"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id")
    )

    event: Mapped[str] = mapped_column(String(50))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class TeacherClassroom(Base):
    __tablename__ = "teacher_classrooms"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id")
    )

    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id")
    )

    __table_args__ = (
        UniqueConstraint("teacher_id", "classroom_id"),
    )


class ParentAccessGrant(Base):
    __tablename__ = "parent_access_grants"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    parent_id: Mapped[int] = mapped_column(
        ForeignKey("parents.id")
    )

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id")
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    __table_args__ = (
        UniqueConstraint("parent_id", "student_id"),
    )
