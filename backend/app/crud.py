
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app import models


def get_record(db, model, record_id):
    record = db.get(model, record_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    return record


def list_records(db, model, skip=0, limit=100):
    statement = (
        select(model)
        .order_by(model.id)
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def require_reference(db, model, record_id):
    record = db.get(model, record_id)

    if record is None:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid reference: {model.__name__}"
        )

    return record


def validate_relationships(db, model, data):
    if model is models.Classroom:
        year = require_reference(
            db,
            models.AcademicYear,
            data["academic_year_id"]
        )

        if year.institution_id != data["institution_id"]:
            raise HTTPException(
                422,
                "Academic year belongs to another institution"
            )

    if model in (models.Subject, models.Enrollment):
        classroom = require_reference(
            db,
            models.Classroom,
            data["classroom_id"]
        )

        semester_id = data.get("semester_id")

        if semester_id is not None:
            semester = require_reference(
                db,
                models.Semester,
                semester_id
            )

            if semester.classroom_id != classroom.id:
                raise HTTPException(
                    422,
                    "Semester belongs to another classroom"
                )

        if model is models.Enrollment:
            student = require_reference(
                db,
                models.Student,
                data["student_id"]
            )

            if student.institution_id != classroom.institution_id:
                raise HTTPException(
                    422,
                    "Student belongs to another institution"
                )

        if model is models.Subject and data.get("teacher_id"):
            teacher = require_reference(
                db,
                models.Teacher,
                data["teacher_id"]
            )

            if teacher.institution_id != classroom.institution_id:
                raise HTTPException(
                    422,
                    "Teacher belongs to another institution"
                )


def commit_changes(db):
    try:
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=(
                "Duplicate record, invalid reference, "
                "or database constraint violation"
            )
        )


def create_record(db, model, payload):
    data = payload.model_dump()

    validate_relationships(db, model, data)

    record = model(**data)

    db.add(record)
    commit_changes(db)
    db.refresh(record)

    return record


def update_record(db, model, record_id, payload):
    record = get_record(db, model, record_id)

    data = payload.model_dump()

    # Prevent changing ownership and relationship IDs
    # through ordinary update requests.
    for key, value in data.items():
        if key.endswith("_id"):
            if getattr(record, key) != value:
                raise HTTPException(
                    409,
                    f"Changing {key} is not supported"
                )

    validate_relationships(db, model, data)

    for key, value in data.items():
        setattr(record, key, value)

    commit_changes(db)
    db.refresh(record)

    return record


def delete_record(db, model, record_id):
    record = get_record(db, model, record_id)

    db.delete(record)
    commit_changes(db)
