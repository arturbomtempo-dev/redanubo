from datetime import date, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.core.cloudinary import upload_image
from app.core.deps import get_current_staff_user
from app.core.jwt import create_access_token, verify_token
from app.db.dependencies import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.login_schema import LoginRequest, LoginResponse, RefreshRequest
from app.schemas.user_schema import (
    AlumniBroadcastResponse,
    UserCreate,
    UserListResponse,
    UserResponse,
    UserUpdate,
)
from app.services.notification_service import NotificationService
from app.services.user_service import UserService
from app.utils.parsers import parse_optional_role, parse_optional_status

router = APIRouter(prefix='/users', tags=['users'])


@router.post('', response_model=UserResponse, status_code=http_status.HTTP_201_CREATED)
def create_user(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: UserRole = Form(...),
    cpf: str | None = Form(None),
    phone: str | None = Form(None),
    birth_date: date | None = Form(None),
    profile_image: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    user_data = UserCreate(
        name=name,
        email=email,
        password=password,
        role=role,
        cpf=cpf,
        phone=phone,
        birth_date=birth_date,
    )

    service = UserService(db)

    profile_image_url = None
    if profile_image:
        profile_image_url = upload_image(profile_image)

    return service.create_user(user_data, profile_image_url)


@router.get('', response_model=list[UserListResponse])
def get_users(db: Session = Depends(get_db)):
    service = UserService(db)
    return service.get_users()


@router.get('/alumni', response_model=list[UserListResponse])
def get_alumni(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    service = UserService(db)
    return service.get_alumni()


@router.post('/alumni/broadcast', response_model=AlumniBroadcastResponse)
def broadcast_alumni_email(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    notification_service = NotificationService(db)
    result = notification_service.broadcast_testimonial_request()
    return result


@router.post('/alumni/{user_id}/notify', response_model=AlumniBroadcastResponse)
def notify_single_alumni(
    user_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    notification_service = NotificationService(db)
    result = notification_service.send_testimonial_request_to_single_alumni(user_id)
    return result


@router.get('/{user_id}', response_model=UserResponse)
def get_user(user_id: UUID, db: Session = Depends(get_db)):
    service = UserService(db)
    return service.get_user(user_id)


@router.patch('/{user_id}', response_model=UserResponse)
def update_user(
    user_id: UUID,
    name: str | None = Form(None),
    email: str | None = Form(None),
    cpf: str | None = Form(None),
    phone: str | None = Form(None),
    birth_date: date | None = Form(None),
    password: str | None = Form(None),
    user_status: str | None = Form(None, alias='status'),
    role: str | None = Form(None),
    profile_image: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    status_enum = parse_optional_status(user_status)
    role_enum = parse_optional_role(role)

    user_data = UserUpdate(
        name=name,
        email=email,
        cpf=cpf,
        phone=phone,
        birth_date=birth_date,
        password=password,
        status=status_enum,
        role=role_enum,
    )

    service = UserService(db)

    profile_image_url = None
    if profile_image:
        profile_image_url = upload_image(profile_image)

    return service.update_user(user_id, user_data, profile_image_url)


@router.delete('/{user_id}', status_code=http_status.HTTP_204_NO_CONTENT)
def delete_user(user_id: UUID, db: Session = Depends(get_db)):
    service = UserService(db)
    service.delete_user(user_id)


@router.post('/login', response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    service = UserService(db)
    user = service.authenticate_user(payload.email, payload.password)
    access_token = create_access_token(user.id, user.role)
    refresh_token = create_access_token(
        user.id, user.role, token_duration=timedelta(days=7), token_type='refresh'
    )

    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'bearer',
        'user': user,
    }


@router.post('/refresh')
def use_refresh_token(body: RefreshRequest, db: Session = Depends(get_db)):
    payload = verify_token(body.refresh_token, expected_type='refresh')
    user_id = payload.get('sub')

    service = UserService(db)
    user = service.get_user(UUID(user_id))

    access_token = create_access_token(user.id, user.role)

    return {
        'access_token': access_token,
        'token_type': 'bearer',
        'user': user,
    }
