
from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app import models

from app.auth_models import (
    User, RefreshSession,
    TeacherClassroom, LoginAuditLog
)

from app.auth_schemas import (
    UserCreate, UserRead,
    AccountStatus, TeacherAssignment
)

from app.dependencies import require_roles
from app.security import hash_password


router = APIRouter(
    prefix="/api/v1/users",
    tags=["User Management"]
)

admin_only = require_roles(
    "platform_admin", "institution_admin"
)


def validate_scope(admin, institution_id):
    if admin.role == "institution_admin":
        if (
            institution_id is None
            or institution_id != admin.institution_id
        ):
            raise HTTPException(
                403, "Institution access denied"
            )


@router.post("/", response_model=UserRead, status_code=201)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_only)
):
    data = payload.model_dump()

    if admin.role == "institution_admin":
        if payload.role not in ("teacher", "student"):
            raise HTTPException(
                403, "Cannot create this account role"
            )

        validate_scope(admin, payload.institution_id)

    if payload.role in (
        "institution_admin", "teacher", "student"
    ):
        if not payload.institution_id:
            raise HTTPException(
                422, "Institution is required"
            )

        if not db.get(
            models.Institution,
            payload.institution_id
        ):
            raise HTTPException(
                422, "Invalid institution"
            )

    elif payload.institution_id is not None:
        raise HTTPException(
            422, "Unexpected institution assignment"
        )

    profile_map = {
        "teacher": ("teacher_id", models.Teacher),
        "student": ("student_id", models.Student),
        "parent": ("parent_id", models.Parent)
    }

    for role, (field, model) in profile_map.items():
        profile_id = data[field]

        if payload.role == role:
            if profile_id is None:
                raise HTTPException(
                    422, f"{field} is required"
                )

            profile = db.get(model, profile_id)

            if profile is None:
                raise HTTPException(
                    422, "Profile not found"
                )

            if role in ("teacher", "student"):
                if (
                    profile.institution_id
                    != payload.institution_id
                ):
                    raise HTTPException(
                        422, "Profile institution mismatch"
                    )

        elif profile_id is not None:
            raise HTTPException(
                422, f"Unexpected {field}"
            )

    password = data.pop("password")
    data["email"] = data["email"].lower()

    user = User(
        **data,
        password_hash=hash_password(password)
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "Account or profile already registered"
        )

    return user


@router.get("/", response_model=list[UserRead])
def list_users(
    db: Session = Depends(get_db),
    admin: User = Depends(admin_only)
):
    statement = select(User).order_by(User.id).limit(100)

    if admin.role == "institution_admin":
        statement = statement.where(
            User.institution_id == admin.institution_id,
            User.role.in_(["teacher", "student"])
        )

    return list(db.scalars(statement).all())


@router.patch("/{user_id}/status", response_model=UserRead)
def change_status(
    user_id: int,
    payload: AccountStatus,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_only)
):
    user = db.get(User, user_id)

    if not user:
        raise HTTPException(404, "User not found")

    if user.id == admin.id:
        raise HTTPException(
            403, "Cannot suspend your own account"
        )

    if user.role == "platform_admin":
        raise HTTPException(
            403, "Protected administrator account"
        )

    if admin.role == "institution_admin":
        validate_scope(admin, user.institution_id)

        if user.role not in ("teacher", "student"):
            raise HTTPException(403, "Permission denied")

    user.is_active = payload.is_active
    user.token_version += 1

    db.execute(
        update(RefreshSession)
        .where(RefreshSession.user_id == user.id)
        .values(revoked=True)
    )

    db.add(LoginAuditLog(
        user_id=user.id,
        event=(
            "account_enabled"
            if payload.is_active
            else "account_suspended"
        )
    ))

    db.commit()
    db.refresh(user)

    return user


@router.post("/teacher-assignments", status_code=201)
def assign_teacher(
    payload: TeacherAssignment,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_only)
):
    teacher = db.get(models.Teacher, payload.teacher_id)
    classroom = db.get(
        models.Classroom, payload.classroom_id
    )

    if not teacher or not classroom:
        raise HTTPException(404, "Profile not found")

    if teacher.institution_id != classroom.institution_id:
        raise HTTPException(422, "Institution mismatch")

    validate_scope(admin, teacher.institution_id)

    assignment = TeacherClassroom(
        teacher_id=teacher.id,
        classroom_id=classroom.id
    )

    db.add(assignment)

    try:
        db.commit()
        db.refresh(assignment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Already assigned")

    return {
        "id": assignment.id,
        "teacher_id": teacher.id,
        "classroom_id": classroom.id
    }
