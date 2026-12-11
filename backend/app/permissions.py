
from datetime import datetime, timezone

from fastapi import HTTPException

from sqlalchemy import select, false

from app import models

from app.auth_models import (
    TeacherClassroom,
    ParentAccessGrant
)


def permitted_student_ids(user):
    if user.role == "institution_admin":
        return select(models.Student.id).where(
            models.Student.institution_id
            == user.institution_id
        )

    if user.role == "student":
        return select(models.Student.id).where(
            models.Student.id == user.student_id
        )

    if user.role == "teacher":
        return (
            select(models.Student.id)
            .join(
                models.Enrollment,
                models.Enrollment.student_id
                == models.Student.id
            )
            .join(
                TeacherClassroom,
                TeacherClassroom.classroom_id
                == models.Enrollment.classroom_id
            )
            .where(
                TeacherClassroom.teacher_id
                == user.teacher_id,

                models.Student.institution_id
                == user.institution_id
            )
        )

    if user.role == "parent":
        return (
            select(models.Student.id)
            .join(
                models.StudentParent,
                models.StudentParent.student_id
                == models.Student.id
            )
            .join(
                ParentAccessGrant,
                ParentAccessGrant.student_id
                == models.Student.id
            )
            .where(
                models.StudentParent.parent_id
                == user.parent_id,

                ParentAccessGrant.parent_id
                == user.parent_id,

                ParentAccessGrant.is_active.is_(True),

                ParentAccessGrant.expires_at
                > datetime.now(timezone.utc)
            )
        )

    return select(models.Student.id).where(false())


def scoped_query(user, model):
    query = select(model)

    # Platform administrators manage institution structure,
    # not individual student records by default.
    if user.role == "platform_admin":
        if model in (
            models.District,
            models.Institution,
            models.AcademicYear,
            models.Classroom,
            models.Semester
        ):
            return query

        raise HTTPException(403, "Permission denied")

    if user.role == "government_officer":
        raise HTTPException(
            403, "Use authorized aggregate reports"
        )

    if model is models.Student:
        return query.where(
            model.id.in_(permitted_student_ids(user))
        )

    if model is models.Enrollment:
        query = query.where(
            model.student_id.in_(
                permitted_student_ids(user)
            )
        )

        if user.role == "teacher":
            query = query.where(
                model.classroom_id.in_(
                    select(TeacherClassroom.classroom_id)
                    .where(
                        TeacherClassroom.teacher_id
                        == user.teacher_id
                    )
                )
            )

        return query

    if model is models.Attendance:
        enrollments = scoped_query(
            user, models.Enrollment
        ).with_only_columns(models.Enrollment.id)

        return query.where(
            model.enrollment_id.in_(enrollments)
        )

    if user.role == "institution_admin":
        if model is models.Institution:
            return query.where(
                model.id == user.institution_id
            )

        if model in (
            models.AcademicYear,
            models.Classroom,
            models.Teacher
        ):
            return query.where(
                model.institution_id
                == user.institution_id
            )

        if model in (models.Semester, models.Subject):
            return query.where(
                model.classroom_id.in_(
                    select(models.Classroom.id).where(
                        models.Classroom.institution_id
                        == user.institution_id
                    )
                )
            )

        if model is models.StudentParent:
            return query.where(
                model.student_id.in_(
                    permitted_student_ids(user)
                )
            )

    if user.role == "teacher":
        classrooms = select(
            TeacherClassroom.classroom_id
        ).where(
            TeacherClassroom.teacher_id
            == user.teacher_id
        )

        if model is models.Classroom:
            return query.where(model.id.in_(classrooms))

        if model in (models.Subject, models.Semester):
            return query.where(
                model.classroom_id.in_(classrooms)
            )

        if model is models.Teacher:
            return query.where(
                model.id == user.teacher_id
            )

    if user.role == "parent" and model is models.Parent:
        return query.where(model.id == user.parent_id)

    raise HTTPException(403, "Permission denied")


def scoped_record(db, user, model, record_id):
    record = db.scalar(
        scoped_query(user, model).where(
            model.id == record_id
        )
    )

    if record is None:
        raise HTTPException(404, "Record not found")

    return record


def authorize_write(db, user, model, data):
    if user.role == "platform_admin":
        if model in (
            models.District,
            models.Institution,
            models.AcademicYear,
            models.Classroom,
            models.Semester,
            models.Parent
        ):
            return

    if user.role == "institution_admin":
        if model in (
            models.Student,
            models.Teacher,
            models.AcademicYear,
            models.Classroom
        ):
            if data["institution_id"] == user.institution_id:
                return

        if model in (models.Semester, models.Subject):
            scoped_record(
                db, user, models.Classroom,
                data["classroom_id"]
            )
            return

        if model is models.Enrollment:
            scoped_record(
                db, user, models.Student,
                data["student_id"]
            )

            scoped_record(
                db, user, models.Classroom,
                data["classroom_id"]
            )

            return

        if model is models.StudentParent:
            scoped_record(
                db, user, models.Student,
                data["student_id"]
            )
            return

    if user.role in ("teacher", "institution_admin"):
        if model is models.Attendance:
            scoped_record(
                db, user, models.Enrollment,
                data["enrollment_id"]
            )
            return

    raise HTTPException(403, "Write permission denied")
