
from fastapi import (
    APIRouter, Depends, HTTPException, Query
)

from sqlalchemy import select, inspect
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth_models import User
from app.dependencies import require_roles

from app import institution_models as im
from app import institution_schemas as schemas
from app import institution_service as service


router = APIRouter(
    prefix="/api/v1/management",
    tags=["Institution Management"]
)

admin_only = require_roles(
    "platform_admin", "institution_admin"
)


def serialize(record):
    return {
        column.key: getattr(record, column.key)
        for column in inspect(record).mapper.column_attrs
    }


def register_resource(name, model, input_schema):
    resource = APIRouter(prefix=f"/{name}")

    @resource.post("/", status_code=201)
    def create(
        payload: input_schema,
        db: Session = Depends(get_db),
        user: User = Depends(admin_only)
    ):
        data = payload.model_dump()

        service.validate_resource(
            db, user, model, data
        )

        if model is im.Admission:
            data["created_by"] = user.id

        record = model(**data)

        db.add(record)

        return serialize(
            service.commit_record(db, record)
        )

    @resource.get("/")
    def list_records(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=100),
        db: Session = Depends(get_db),
        user: User = Depends(admin_only)
    ):
        statement = (
            service.scoped_statement(user, model)
            .order_by(model.id)
            .offset(skip)
            .limit(limit)
        )

        return [
            serialize(record)
            for record in db.scalars(statement).all()
        ]

    @resource.get("/{record_id}")
    def read(
        record_id: int,
        db: Session = Depends(get_db),
        user: User = Depends(admin_only)
    ):
        return serialize(
            service.scoped_record(
                db, user, model, record_id
            )
        )

    @resource.put("/{record_id}")
    def update(
        record_id: int,
        payload: input_schema,
        db: Session = Depends(get_db),
        user: User = Depends(admin_only)
    ):
        record = service.scoped_record(
            db, user, model, record_id
        )

        data = payload.model_dump()

        if model is im.Admission:
            if record.status != "pending":
                raise HTTPException(
                    409, "Admission is no longer editable"
                )

        # Prevent changing ownership or structural links.
        immutable_fields = (
            "institution_id",
            "district_id",
            "mandal_id",
            "department_id",
            "classroom_id",
            "course_id",
            "student_id",
            "academic_year_id",
            "education_level",
            "study_year",
            "duration_years",
            "total_semesters"
        )

        for field in immutable_fields:
            if field in data and getattr(record, field) != data[field]:
                raise HTTPException(
                    422, f"{field} cannot be changed"
                )

        service.validate_resource(
            db, user, model, data
        )

        for key, value in data.items():
            setattr(record, key, value)

        return serialize(
            service.commit_record(db, record)
        )

    @resource.delete("/{record_id}")
    def deactivate(
        record_id: int,
        db: Session = Depends(get_db),
        user: User = Depends(admin_only)
    ):
        record = service.scoped_record(
            db, user, model, record_id
        )

        if model in (im.Mandal, im.InstitutionDetail):
            service.require_platform_admin(user)

        # Protect existing academic relationships.
        if model is not im.Admission:
            raise HTTPException(
                409,
                "Master record archival requires dependency review"
            )

        if record.status != "pending":
            raise HTTPException(
                409, "Only pending admissions can be cancelled"
            )

        record.status = "cancelled"
        record.is_active = False

        service.commit_record(db, record)

        return {"message": "Admission cancelled"}

    router.include_router(resource)


resources = [
    ("mandals", im.Mandal, schemas.MandalCreate),

    (
        "institution-details",
        im.InstitutionDetail,
        schemas.InstitutionDetailCreate
    ),

    (
        "departments",
        im.Department,
        schemas.DepartmentCreate
    ),

    ("courses", im.Course, schemas.CourseCreate),

    (
        "class-programs",
        im.ClassProgram,
        schemas.ClassProgramCreate
    ),

    (
        "admissions",
        im.Admission,
        schemas.AdmissionCreate
    )
]


for resource in resources:
    register_resource(*resource)


@router.patch("/institution-details/{record_id}/verify")
def verify_institution(
    record_id: int,
    payload: schemas.VerificationUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(admin_only)
):
    service.require_platform_admin(user)

    record = service.get_record(
        db, im.InstitutionDetail, record_id
    )

    record.verification_status = payload.verification_status

    return serialize(
        service.commit_record(db, record)
    )


@router.patch("/admissions/{record_id}/status")
def update_admission_status(
    record_id: int,
    payload: schemas.AdmissionStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(admin_only)
):
    if user.role != "institution_admin":
        raise HTTPException(403, "Permission denied")

    record = db.scalar(
        select(im.Admission).where(
            im.Admission.id == record_id,
            im.Admission.institution_id == user.institution_id
        ).with_for_update()
    )

    if not record:
        raise HTTPException(404, "Admission not found")

    if record.status != "pending":
        raise HTTPException(
            409, "Admission has already been processed"
        )

    if payload.status == "approved":
        fields = schemas.AdmissionCreate.model_fields

        data = {
            field: getattr(record, field)
            for field in fields
        }

        service.validate_resource(
            db, user, im.Admission, data
        )

    record.status = payload.status

    if payload.status == "cancelled":
        record.is_active = False

    return serialize(
        service.commit_record(db, record)
    )
