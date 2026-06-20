import datetime
from datetime import timedelta
from uuid import uuid4

from jose import jwt

from app.core.config import settings
from app.exceptions.base import DomainValidationError
from app.models.enums import UserRole


def create_access_token(
    user_id: str,
    role: UserRole | str,
    token_duration: timedelta | None = None,
    token_type: str = 'access',
    jti: str | None = None,
):
    if token_duration is None:
        token_duration = timedelta(minutes=settings.access_token_expire_minutes)

    now = datetime.datetime.now(datetime.UTC)
    expiration_date = now + token_duration

    role_value = role.value if hasattr(role, 'value') else str(role)

    payload = {
        'sub': str(user_id),
        'role': role_value,
        'token_type': token_type,
        'exp': int(expiration_date.timestamp()),
        'iat': int(now.timestamp()),
    }

    if token_type == 'refresh':
        payload['jti'] = jti or str(uuid4())

    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def create_magic_link_token(user_id: str, role: UserRole | str) -> str:
    """Create a 7-day JWT for magic-link email authentication.

    The ``token_type`` is set to ``'magic_link'`` so it cannot be used as a
    regular access token. Exchange it at ``GET /auth/magic-link?token=<token>``
    to obtain a standard access + refresh token pair.
    """
    return create_access_token(
        user_id=user_id,
        role=role,
        token_duration=timedelta(days=7),
        token_type='magic_link',
    )


def verify_token(token: str, expected_type: str | None = None) -> dict:
    """Decode and verify JWT, returning its payload dict.

    If `expected_type` is provided, the token's `token_type` claim must match
    (e.g. 'access' or 'refresh'). On decode error a `JWTError` is raised and
    handled by the global handler; on missing `sub` or mismatched type a
    `DomainValidationError(401)` is raised.
    """
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    if not payload.get('sub'):
        raise DomainValidationError(
            'Token missing subject (sub) claim',
            status_code=401,
            error_type='authentication_error',
            title='Authentication failed',
        )

    if expected_type and payload.get('token_type') != expected_type:
        raise DomainValidationError(
            f"Expected token type '{expected_type}'",
            status_code=401,
            error_type='authentication_error',
            title='Authentication failed',
        )

    if expected_type == 'refresh' and not payload.get('jti'):
        raise DomainValidationError(
            'Refresh token missing jti claim',
            status_code=401,
            error_type='authentication_error',
            title='Authentication failed',
        )

    return payload
