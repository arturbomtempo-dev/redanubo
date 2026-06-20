from datetime import timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.jwt import create_access_token, verify_token
from app.db.dependencies import get_db
from app.schemas.login_schema import LoginResponse
from app.services.user_service import UserService

router = APIRouter(prefix='/auth', tags=['auth'])


@router.get('/magic-link', response_model=LoginResponse)
def exchange_magic_link(
    token: str = Query(..., description='Magic link JWT token from email'),
    db: Session = Depends(get_db),
):
    """Exchange a magic link token for a full authentication session.

    Verifies the JWT has token_type='magic_link', loads the corresponding user,
    and returns a standard access + refresh token pair. This endpoint is public
    so alumni can authenticate directly from email without a password.
    """
    payload = verify_token(token, expected_type='magic_link')
    user_id = payload.get('sub')

    service = UserService(db)
    user = service.get_user(UUID(user_id))

    access_token = create_access_token(user.id, user.role)
    refresh_token = create_access_token(
        user.id,
        user.role,
        token_duration=timedelta(days=7),
        token_type='refresh',
    )

    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'bearer',
        'user': user,
    }
