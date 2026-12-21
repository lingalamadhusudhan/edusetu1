
from datetime import date
from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, Field, EmailStr
)


EducationLevel = Literal[
    "school", "intermediate", "degree"
]

ManagementType = Literal[
    "government", "private", "aided"
]


class InputSchema(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )


class MandalCreate(InputSchema):
    district_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=150)
    code: str = Field(min_length=1, max_length=50)


class InstitutionDetailCreate(InputSchema):
    institution_id: int = Field(gt=0)
    mandal_id: int = Field(gt=0)

    management_type: ManagementType
    education_level: EducationLevel

    official_code: str | None = Field(
        default=None, max_length=80
    )

    affiliation: str | None = Field(
        default=None, max_length=200
    )

    email: EmailStr | None = None

    phone: str | None = Field(
        default=None, max_length=20
    )


class DepartmentCreate(InputSchema):
    institution_id: int = Field(gt=0)

    name: str = Field(min_length=1, max_length=150)
    code: str = Field(min_length=1, max_length=50)


class CourseCreate(InputSchema):
    institution_id: int = Field(gt=0)
    department_id: int = Field(gt=0)

    name: str = Field(min_length=1, max_length=150)
    code: str = Field(min_length=1, max_length=50)

    education_level: EducationLevel

    duration_years: int = Field(ge=1, le=10)
    total_semesters: int = Field(default=0, ge=0, le=20)


class ClassProgramCreate(InputSchema):
    institution_id: int = Field(gt=0)
    classroom_id: int = Field(gt=0)
    course_id: int = Field(gt=0)

    study_year: int = Field(ge=1, le=10)


class AdmissionCreate(InputSchema):
    institution_id: int = Field(gt=0)
    academic_year_id: int = Field(gt=0)
    course_id: int = Field(gt=0)
    classroom_id: int = Field(gt=0)
    student_id: int = Field(gt=0)

    application_number: str = Field(
        min_length=1, max_length=80
    )

    application_date: date


class VerificationUpdate(InputSchema):
    verification_status: Literal[
        "pending", "verified", "rejected"
    ]


class AdmissionStatusUpdate(InputSchema):
    status: Literal[
        "approved", "rejected", "cancelled"
    ]
