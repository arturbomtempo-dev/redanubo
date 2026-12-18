from uuid import UUID

from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.jwt import verify_token
from app.db.dependencies import get_db
from app.models.enums import UserRole
from app.services.user_service import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/users/login')
db_dependency = Depends(get_db)


async def get_current_user(request: Request, db: Session = db_dependency):
    token = await oauth2_scheme(request)
    payload = verify_token(token, expected_type='access')
    user_id = payload.get('sub')
    if not user_id:
        raise HTTPException(status_code=401, detail='Invalid token payload')
    service = UserService(db)
    user = service.get_user(UUID(user_id))
    return user


async def get_current_staff_user(request: Request, db: Session = db_dependency):
    user = await get_current_user(request, db)
    if user.role != UserRole.STAFF:
        raise HTTPException(status_code=403, detail='Forbidden: staff only')
    return user


async def get_current_teacher_user(request: Request, db: Session = db_dependency):
    user = await get_current_user(request, db)
    if user.role != UserRole.TEACHER:
        raise HTTPException(status_code=403, detail='Forbidden: teacher only')
    return user


async def get_current_alumni_user(request: Request, db: Session = db_dependency):
    user = await get_current_user(request, db)
    if user.role != UserRole.ALUMNI:
        raise HTTPException(status_code=403, detail='Forbidden: alumni only')
    return user
