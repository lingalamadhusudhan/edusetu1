
from datetime import datetime, timezone

from fastapi import (
    APIRouter, Depends, HTTPException,
    Request, Response
)

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.database import get_db

from app.auth_models import (
    User, RefreshSession, LoginAuditLog
)

from app.auth_schemas import (
    LoginRequest, TokenResponse, UserRead
)

from app.dependencies import get_current_user

from app.security import (
    DUMMY_HASH,
    verify_password,
    create_access_token,
    create_refresh_session,
    hash_refresh_token,
    set_refresh_cookie,
    clear_refresh_cookie
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    user = db.scalar(
        select(User).where(
            User.email == payload.email.lower()
        )
    )

    password_hash = (
        user.password_hash if user else DUMMY_HASH
    )

    valid = verify_password(
        payload.password, password_hash
    )

    if not user or not valid or not user.is_active:
        db.add(LoginAuditLog(
            user_id=user.id if user else None,
            event="login_failed"
        ))

        db.commit()

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    refresh_token = create_refresh_session(db, user)

    db.add(LoginAuditLog(
        user_id=user.id,
        event="login_success"
    ))

    db.commit()

    set_refresh_cookie(response, refresh_token)

    response.headers["Cache-Control"] = "no-store"

    return {
        "access_token": create_access_token(user),
        "user": user
    }


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    token = request.cookies.get("edusetu_refresh")

    if not token:
        raise HTTPException(401, "Session unavailable")

    session = db.scalar(
        select(RefreshSession)
        .where(
            RefreshSession.token_hash
            == hash_refresh_token(token)
        )
        .with_for_update()
    )

    now = datetime.now(timezone.utc)

    if not session or session.expires_at <= now:
        raise HTTPException(401, "Session expired")

    user = db.get(User, session.user_id)

    if not user or not user.is_active:
        raise HTTPException(401, "Account unavailable")

    if session.revoked:
        # Possible reuse of a rotated refresh token.
        db.execute(
            update(RefreshSession)
            .where(RefreshSession.user_id == user.id)
            .values(revoked=True)
        )

        user.token_version += 1

        db.add(LoginAuditLog(
            user_id=user.id,
            event="refresh_token_reuse"
        ))

        db.commit()

        raise HTTPException(401, "Session revoked")

    session.revoked = True

    new_token = create_refresh_session(db, user)

    db.commit()

    set_refresh_cookie(response, new_token)

    response.headers["Cache-Control"] = "no-store"

    return {
        "access_token": create_access_token(user),
        "user": user
    }


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/logout", status_code=204)
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    token = request.cookies.get("edusetu_refresh")

    if token:
        session = db.scalar(
            select(RefreshSession)
            .where(
                RefreshSession.token_hash
                == hash_refresh_token(token)
            )
            .with_for_update()
        )

        if session and not session.revoked:
            user = db.get(User, session.user_id)

            db.execute(
                update(RefreshSession)
                .where(
                    RefreshSession.user_id
                    == session.user_id
                )
                .values(revoked=True)
            )

            if user:
                user.token_version += 1

            db.add(LoginAuditLog(
                user_id=session.user_id,
                event="logout"
            ))

            db.commit()

    clear_refresh_cookie(response)
    response.status_code = 204

    return response
