
import hashlib
import secrets

from datetime import datetime, timedelta, timezone

import jwt

from pwdlib import PasswordHash
from fastapi import HTTPException

from app.config import settings
from app.auth_models import RefreshSession


password_hasher = PasswordHash.recommended()

DUMMY_HASH = password_hasher.hash(
    secrets.token_urlsafe(32)
)

ALGORITHM = "HS256"
ISSUER = "edusetu"
AUDIENCE = "edusetu-api"


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hasher.verify(password, hashed)


def create_access_token(user):
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user.id),
        "ver": user.token_version,
        "type": "access",
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.access_token_expire_minutes
        ),
        "jti": secrets.token_hex(16)
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=ALGORITHM
    )


def decode_access_token(token):
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={
                "require": [
                    "sub", "exp", "iat", "jti",
                    "ver", "type", "iss", "aud"
                ]
            }
        )

        if payload["type"] != "access":
            raise ValueError("Invalid token type")

        return payload

    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"}
        )


def hash_refresh_token(token):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def create_refresh_session(db, user):
    raw_token = secrets.token_urlsafe(48)

    session = RefreshSession(
        user_id=user.id,
        token_hash=hash_refresh_token(raw_token),
        expires_at=datetime.now(timezone.utc)
        + timedelta(days=settings.refresh_token_expire_days),
        revoked=False
    )

    db.add(session)

    return raw_token


def set_refresh_cookie(response, token):
    response.set_cookie(
        key="edusetu_refresh",
        value=token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="strict",
        path="/api/v1/auth",
        max_age=settings.refresh_token_expire_days * 86400
    )


def clear_refresh_cookie(response):
    response.delete_cookie(
        key="edusetu_refresh",
        path="/api/v1/auth",
        secure=settings.cookie_secure,
        httponly=True,
        samesite="strict"
    )
