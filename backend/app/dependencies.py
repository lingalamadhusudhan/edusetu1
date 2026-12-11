
from fastapi import Depends, HTTPException

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.auth_models import User
from app.security import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None
    = Depends(bearer_scheme),

    db: Session = Depends(get_db)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    payload = decode_access_token(
        credentials.credentials
    )

    try:
        user_id = int(payload["sub"])
    except (ValueError, TypeError):
        raise HTTPException(401, "Invalid token")

    user = db.get(User, user_id)

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Account unavailable"
        )

    if payload["ver"] != user.token_version:
        raise HTTPException(
            status_code=401,
            detail="Session revoked"
        )

    return user


def require_roles(*allowed_roles):
    def check_role(
        user: User = Depends(get_current_user)
    ):
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Permission denied"
            )

        return user

    return check_role
