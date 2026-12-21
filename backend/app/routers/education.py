

from fastapi import (
    APIRouter, Depends, Query, HTTPException
)

from sqlalchemy.orm import Session

from app import models, schemas, crud
from app.database import get_db

from app.auth_models import User
from app.dependencies import get_current_user

from app.permissions import (
    scoped_query,
    scoped_record,
    authorize_write
)


router = APIRouter(prefix="/api/v1")


def register_crud(
    resource,
    model,
    create_schema,
    read_schema
):
    resource_router = APIRouter(
        prefix=f"/{resource}",
        tags=[resource]
    )

    @resource_router.post(
        "/",
        response_model=read_schema,
        status_code=201
    )
    def create(
        payload: create_schema,
        db: Session = Depends(get_db),
        user: User = Depends(get_current_user)
    ):
        authorize_write(
            db, user, model, payload.model_dump()
        )

        return crud.create_record(
            db, model, payload
        )

    @resource_router.get(
        "/",
        response_model=list[read_schema]
    )
    def read_all(
        skip: int = Query(default=0, ge=0),
        limit: int = Query(default=100, ge=1, le=100),
        db: Session = Depends(get_db),
        user: User = Depends(get_current_user)
    ):
        statement = (
            scoped_query(user, model)
            .order_by(model.id)
            .offset(skip)
            .limit(limit)
        )

        return list(db.scalars(statement).all())

    @resource_router.get(
        "/{record_id}",
        response_model=read_schema
    )
    def read_one(
        record_id: int,
        db: Session = Depends(get_db),
        user: User = Depends(get_current_user)
    ):
        return scoped_record(
            db, user, model, record_id
        )

    @resource_router.put(
        "/{record_id}",
        response_model=read_schema
    )
    def update(
        record_id: int,
        payload: create_schema,
        db: Session = Depends(get_db),
        user: User = Depends(get_current_user)
    ):
        scoped_record(
            db, user, model, record_id
        )

        authorize_write(
            db, user, model, payload.model_dump()
        )

        return crud.update_record(
            db, model, record_id, payload
        )

    @resource_router.delete("/{record_id}")
    def delete(
        record_id: int,
        user: User = Depends(get_current_user)
    ):
        # Permanent deletion of education records
        # is disabled until archival is implemented.
        raise HTTPException(
            status_code=403,
            detail="Permanent deletion is disabled"
        )

    router.include_router(resource_router)


register_crud(
    "districts",
    models.District,
    schemas.DistrictCreate,
    schemas.DistrictRead
)

register_crud(
    "institutions",
    models.Institution,
    schemas.InstitutionCreate,
    schemas.InstitutionRead
)

register_crud(
    "academic-years",
    models.AcademicYear,
    schemas.AcademicYearCreate,
    schemas.AcademicYearRead
)

register_crud(
    "classrooms",
    models.Classroom,
    schemas.ClassroomCreate,
    schemas.ClassroomRead
)

register_crud(
    "semesters",
    models.Semester,
    schemas.SemesterCreate,
    schemas.SemesterRead
)

register_crud(
    "students",
    models.Student,
    schemas.StudentCreate,
    schemas.StudentRead
)

register_crud(
    "teachers",
    models.Teacher,
    schemas.TeacherCreate,
    schemas.TeacherRead
)

register_crud(
    "parents",
    models.Parent,
    schemas.ParentCreate,
    schemas.ParentRead
)

register_crud(
    "student-parents",
    models.StudentParent,
    schemas.StudentParentCreate,
    schemas.StudentParentRead
)

register_crud(
    "subjects",
    models.Subject,
    schemas.SubjectCreate,
    schemas.SubjectRead
)

register_crud(
    "enrollments",
    models.Enrollment,
    schemas.EnrollmentCreate,
    schemas.EnrollmentRead
)

register_crud(
    "attendance",
    models.Attendance,
    schemas.AttendanceCreate,
    schemas.AttendanceRead
)
