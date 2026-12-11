from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Student

router = APIRouter(tags=["students"])

DENIED_ROLES = {
    "gov_officer",
    "government_officer",
    "govt_officer",
    "officer",
}


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    institution_id: int
    admission_number: str
    full_name: str
    date_of_birth: date
    email: Optional[str] = None
    created_at: Optional[datetime] = None


@router.get("/", response_model=list[StudentOut])
def list_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    role = (getattr(current_user, "role", "") or "").lower()

    if role in DENIED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Government officers cannot access private student records",
        )

    query = db.query(Student)

    if role != "platform_admin":
        institution_id = getattr(current_user, "institution_id", None)
        if institution_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is not scoped to an institution",
            )
        query = query.filter(Student.institution_id == institution_id)

    return query.offset(skip).limit(limit).all()
