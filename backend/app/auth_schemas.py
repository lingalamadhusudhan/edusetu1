
from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, EmailStr, Field
)


Role = Literal[
    "platform_admin",
    "government_officer",
    "institution_admin",
    "teacher",
    "parent",
    "student"
]


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=1, max_length=128
    )


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(
        min_length=1, max_length=150
    )

    email: EmailStr

    password: str = Field(
        min_length=12, max_length=128
    )

    role: Role

    institution_id: int | None = Field(
        default=None, gt=0
    )

    teacher_id: int | None = Field(
        default=None, gt=0
    )

    parent_id: int | None = Field(
        default=None, gt=0
    )

    student_id: int | None = Field(
        default=None, gt=0
    )


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    role: Role
    institution_id: int | None
    teacher_id: int | None
    parent_id: int | None
    student_id: int | None
    is_active: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead


class AccountStatus(BaseModel):
    is_active: bool


class TeacherAssignment(BaseModel):
    teacher_id: int = Field(gt=0)
    classroom_id: int = Field(gt=0)
