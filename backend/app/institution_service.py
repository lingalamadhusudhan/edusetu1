
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app import models
from app import institution_models as im


def require_platform_admin(user):
    if user.role != "platform_admin":
        raise HTTPException(403, "Platform access required")


def check_institution_scope(user, institution_id):
    if user.role == "platform_admin":
        return

    if (
        user.role == "institution_admin"
        and user.institution_id is not None
        and user.institution_id == institution_id
    ):
        return

    raise HTTPException(403, "Institution access denied")


def get_record(db, model, record_id):
    record = db.get(model, record_id)

    if record is None:
        raise HTTPException(404, "Record not found")

    return record


def get_owned_record(db, model, record_id, institution_id):
    record = db.scalar(
        select(model).where(
            model.id == record_id,
            model.institution_id == institution_id
        )
    )

    if record is None:
        raise HTTPException(404, "Related record not found")

    return record


def get_active_owned_record(
    db, model, record_id, institution_id
):
    record = get_owned_record(
        db, model, record_id, institution_id
    )

    if not record.is_active:
        raise HTTPException(409, "Related record is inactive")

    return record


def validate_resource(db, user, model, data):
    if model is im.Mandal:
        require_platform_admin(user)

        get_record(
            db, models.District, data["district_id"]
        )

        return

    institution_id = data["institution_id"]

    check_institution_scope(user, institution_id)

    institution = get_record(
        db, models.Institution, institution_id
    )

    if model is im.InstitutionDetail:
        require_platform_admin(user)

        mandal = get_record(
            db, im.Mandal, data["mandal_id"]
        )

        if (
            not mandal.is_active
            or mandal.district_id != institution.district_id
        ):
            raise HTTPException(
                422, "Invalid institution mandal"
            )

        return

    if model is im.Department:
        return

    if model is im.Course:
        get_active_owned_record(
            db, im.Department,
            data["department_id"],
            institution_id
        )

        detail = db.scalar(
            select(im.InstitutionDetail).where(
                im.InstitutionDetail.institution_id
                == institution_id
            )
        )

        if (
            not detail
            or not detail.is_active
            or detail.education_level
            != data["education_level"]
        ):
            raise HTTPException(
                422, "Course education level mismatch"
            )

        return

    if model is im.ClassProgram:
        get_owned_record(
            db, models.Classroom,
            data["classroom_id"], institution_id
        )

        course = get_active_owned_record(
            db, im.Course,
            data["course_id"], institution_id
        )

        if data["study_year"] > course.duration_years:
            raise HTTPException(
                422, "Invalid course study year"
            )

        return

    if model is im.Admission:
        if user.role != "institution_admin":
            raise HTTPException(
                403, "Institution administrator required"
            )

        detail = db.scalar(
            select(im.InstitutionDetail).where(
                im.InstitutionDetail.institution_id
                == institution_id
            )
        )

        if (
            not detail
            or not detail.is_active
            or detail.verification_status != "verified"
        ):
            raise HTTPException(
                409, "Institution is not verified"
            )

        get_owned_record(
            db, models.Student,
            data["student_id"], institution_id
        )

        get_owned_record(
            db, models.AcademicYear,
            data["academic_year_id"], institution_id
        )

        classroom = get_owned_record(
            db, models.Classroom,
            data["classroom_id"], institution_id
        )

        if classroom.academic_year_id != data["academic_year_id"]:
            raise HTTPException(
                422, "Classroom academic year mismatch"
            )

        get_active_owned_record(
            db, im.Course,
            data["course_id"], institution_id
        )

        mapping = db.scalar(
            select(im.ClassProgram).where(
                im.ClassProgram.institution_id == institution_id,
                im.ClassProgram.classroom_id
                == data["classroom_id"],
                im.ClassProgram.course_id
                == data["course_id"],
                im.ClassProgram.is_active.is_(True)
            )
        )

        if not mapping:
            raise HTTPException(
                422, "Class is not assigned to this course"
            )

        return

    raise HTTPException(403, "Unsupported resource")


def scoped_statement(user, model):
    statement = select(model)

    if model is im.Admission:
        if user.role != "institution_admin":
            raise HTTPException(403, "Permission denied")

    if user.role == "platform_admin":
        return statement

    if (
        user.role != "institution_admin"
        or user.institution_id is None
    ):
        raise HTTPException(403, "Permission denied")

    if model is im.Mandal:
        return statement.where(model.is_active.is_(True))

    return statement.where(
        model.institution_id == user.institution_id
    )


def scoped_record(db, user, model, record_id):
    record = db.scalar(
        scoped_statement(user, model).where(
            model.id == record_id
        )
    )

    if not record:
        raise HTTPException(404, "Record not found")

    return record


def commit_record(db, record):
    try:
        db.commit()
        db.refresh(record)
    except IntegrityError:
        db.rollback()

        raise HTTPException(
            409, "Duplicate or conflicting record"
        )

    return record
