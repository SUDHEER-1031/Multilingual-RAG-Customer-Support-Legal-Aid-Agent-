import datetime as dt
import uuid
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.db.models import User
from app.db.session import get_db

bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    password_bytes = plain_password.encode("utf-8")
    if len(password_bytes) > 72:
        raise AppError(
            "Password must not exceed 72 UTF-8 bytes.",
            status_code=422,
            error_code="password_too_long",
        )
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against its bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )
    except ValueError:
        return False


def create_access_token(user_id: uuid.UUID, role: str, expires_minutes: int | None = None) -> str:
    """Create a signed JWT access token."""
    settings = get_settings()
    now = dt.datetime.now(dt.timezone.utc)
    expire_delta = dt.timedelta(minutes=expires_minutes or settings.access_token_expire_minutes)
    payload = {
        "sub": str(user_id),
        "role": role,
        "type": "access",
        "iat": now,
        "exp": now + expire_delta,
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    """Decode and validate a JWT access token."""
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.ExpiredSignatureError as exc:
        raise AppError(
            "Authentication token has expired.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="token_expired",
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise AppError(
            "Invalid authentication token.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="invalid_token",
        ) from exc

    if payload.get("type") != "access" or not payload.get("sub"):
        raise AppError(
            "Invalid authentication token payload.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="invalid_token",
        )
    return payload


def _load_user_from_credentials(
    credentials: HTTPAuthorizationCredentials | None,
    db: Session,
    required: bool,
) -> User | None:
    if credentials is None or not credentials.credentials:
        if required:
            raise AppError(
                "Authentication credentials were not provided.",
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="not_authenticated",
            )
        return None

    payload = decode_access_token(credentials.credentials)
    try:
        user_uuid = uuid.UUID(payload["sub"])
    except ValueError as exc:
        raise AppError(
            "Invalid token subject.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="invalid_token",
        ) from exc

    user = db.scalar(select(User).where(User.id == user_uuid))
    if user is None or not user.is_active:
        raise AppError(
            "User account is inactive or no longer exists.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="user_inactive",
        )
    return user


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Require a valid authenticated user."""
    user = _load_user_from_credentials(credentials, db, required=True)
    assert user is not None
    return user


def get_optional_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    """Optionally authenticate a user when a Bearer token is supplied."""
    return _load_user_from_credentials(credentials, db, required=False)


def require_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """Enforce administrator RBAC permissions."""
    if current_user.role != "admin":
        raise AppError(
            "Administrator privileges are required for this action.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="forbidden",
        )
    return current_user
