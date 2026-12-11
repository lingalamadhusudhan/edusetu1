
from datetime import date, datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    model_validator
)


class InputSchema(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )


class OutputSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class DistrictCreate(InputSchema):
    name: str = Field(min_length=1, max_length=100)
    state: str = Field(
        default="Andhra Pradesh",
        max_length=100
    )


class DistrictRead(DistrictCreate, OutputSchema):
    pass


class InstitutionCreate(InputSchema):
    name: str = Field(min_length=1, max_length=200)
    code: str = Field(min_length=1, max_length=50)

    institution_type: Literal[
        "school",
        "intermediate",
        "degree"
    ]

    district_id: int = Field(gt=0)
    address: str = Field(min_length=1, max_length=500)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=20)


class InstitutionRead(InstitutionCreate, OutputSchema):
    pass


class DateRange(InputSchema):
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError(
                "End date must be after start date"
            )

        return self


class AcademicYearCreate(DateRange):
    institution_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=30)


class AcademicYearRead(AcademicYearCreate, OutputSchema):
    pass


class ClassroomCreate(InputSchema):
    institution_id: int = Field(gt=0)
    academic_year_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=100)
    section: str = Field(min_length=1, max_length=30)

    department: str | None = Field(
        default=None,
        max_length=100
    )


class ClassroomRead(ClassroomCreate, OutputSchema):
    pass


class SemesterCreate(DateRange):
    classroom_id: int = Field(gt=0)
    number: int = Field(gt=0)


class SemesterRead(SemesterCreate, OutputSchema):
    pass


class StudentCreate(InputSchema):
    institution_id: int = Field(gt=0)

    admission_number: str = Field(
        min_length=1,
        max_length=50
    )

    full_name: str = Field(min_length=1, max_length=150)
    date_of_birth: date
    email: EmailStr | None = None

    @model_validator(mode="after")
    def validate_birth_date(self):
        if self.date_of_birth > date.today():
            raise ValueError(
                "Date of birth cannot be in the future"
            )

        return self


class StudentRead(StudentCreate, OutputSchema):
    pass


class TeacherCreate(InputSchema):
    institution_id: int = Field(gt=0)
    employee_code: str = Field(min_length=1, max_length=50)
    full_name: str = Field(min_length=1, max_length=150)
    email: EmailStr

    qualification: str | None = Field(
        default=None,
        max_length=150
    )

    designation: str = Field(min_length=1, max_length=100)


class TeacherRead(TeacherCreate, OutputSchema):
    pass


class ParentCreate(InputSchema):
    full_name: str = Field(min_length=1, max_length=150)
    phone: str = Field(min_length=7, max_length=20)
    email: EmailStr | None = None


class ParentRead(ParentCreate, OutputSchema):
    pass


class StudentParentCreate(InputSchema):
    student_id: int = Field(gt=0)
    parent_id: int = Field(gt=0)

    relationship_type: Literal[
        "father",
        "mother",
        "guardian"
    ]


class StudentParentRead(
    StudentParentCreate,
    OutputSchema
):
    pass


class SubjectCreate(InputSchema):
    classroom_id: int = Field(gt=0)
    semester_id: int | None = Field(default=None, gt=0)
    teacher_id: int | None = Field(default=None, gt=0)
    name: str = Field(min_length=1, max_length=100)
    code: str = Field(min_length=1, max_length=50)


class SubjectRead(SubjectCreate, OutputSchema):
    pass


class EnrollmentCreate(InputSchema):
    student_id: int = Field(gt=0)
    classroom_id: int = Field(gt=0)
    semester_id: int | None = Field(default=None, gt=0)

    roll_number: str = Field(
        min_length=1,
        max_length=30
    )


class EnrollmentRead(EnrollmentCreate, OutputSchema):
    pass


class AttendanceCreate(InputSchema):
    enrollment_id: int = Field(gt=0)
    attendance_date: date

    status: Literal[
        "present",
        "absent",
        "late",
        "leave"
    ]

    remarks: str | None = Field(
        default=None,
        max_length=250
    )


class AttendanceRead(AttendanceCreate, OutputSchema):
    pass
