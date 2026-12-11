
from fastapi import (
    APIRouter,
    Depends,
    Query,
    Response
)

from sqlalchemy.orm import Session

from app import models, schemas, crud
from app.database import get_db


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
        db: Session = Depends(get_db)
    ):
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
        db: Session = Depends(get_db)
    ):
        return crud.list_records(
            db, model, skip, limit
        )

    @resource_router.get(
        "/{record_id}",
        response_model=read_schema
    )
    def read_one(
        record_id: int,
        db: Session = Depends(get_db)
    ):
        return crud.get_record(
            db, model, record_id
        )

    @resource_router.put(
        "/{record_id}",
        response_model=read_schema
    )
    def update(
        record_id: int,
        payload: create_schema,
        db: Session = Depends(get_db)
    ):
        return crud.update_record(
            db, model, record_id, payload
        )

    @resource_router.delete(
        "/{record_id}",
        status_code=204
    )
    def delete(
        record_id: int,
        db: Session = Depends(get_db)
    ):
        crud.delete_record(
            db, model, record_id
        )

        return Response(status_code=204)

    router.include_router(resource_router)


resources = [
    (
        "districts",
        models.District,
        schemas.DistrictCreate,
        schemas.DistrictRead
    ),
    (
        "institutions",
        models.Institution,
        schemas.InstitutionCreate,
        schemas.InstitutionRead
    ),
    (
        "academic-years",
        models.AcademicYear,
        schemas.AcademicYearCreate,
        schemas.AcademicYearRead
    ),
    (
        "classrooms",
        models.Classroom,
        schemas.ClassroomCreate,
        schemas.ClassroomRead
    ),
    (
        "semesters",
        models.Semester,
        schemas.SemesterCreate,
        schemas.SemesterRead
    ),
    (
        "students",
        models.Student,
        schemas.StudentCreate,
        schemas.StudentRead
    ),
    (
        "teachers",
        models.Teacher,
        schemas.TeacherCreate,
        schemas.TeacherRead
    ),
    (
        "parents",
        models.Parent,
        schemas.ParentCreate,
        schemas.ParentRead
    ),
    (
        "student-parents",
        models.StudentParent,
        schemas.StudentParentCreate,
        schemas.StudentParentRead
    ),
    (
        "subjects",
        models.Subject,
        schemas.SubjectCreate,
        schemas.SubjectRead
    ),
    (
        "enrollments",
        models.Enrollment,
        schemas.EnrollmentCreate,
        schemas.EnrollmentRead
    ),
    (
        "attendance",
        models.Attendance,
        schemas.AttendanceCreate,
        schemas.AttendanceRead
    )
]


for resource in resources:
    register_crud(*resource)
