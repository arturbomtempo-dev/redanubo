from uuid import UUID

from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.exceptions.base import ConflictError, NotFoundError, UnauthorizedError
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserUpdate


class UserService:
    def __init__(self, db: Session):
        self.repository = UserRepository(db)

    def create_user(
        self, data: UserCreate, profile_image_url: str | None = None
    ) -> User:
        existing_user = self.repository.get_by_email(data.email)

        if existing_user:
            raise ConflictError('Email already registered')

        if data.cpf is not None:
            existing_cpf = self.repository.get_by_cpf(data.cpf)
            if existing_cpf:
                raise ConflictError('CPF already registered')

        user = User(
            name=data.name,
            email=data.email,
            password=hash_password(data.password),
            cpf=data.cpf,
            phone=data.phone,
            birth_date=data.birth_date,
            role=data.role,
            profile_image=profile_image_url,
        )

        return self.repository.create(user)

    def get_user(self, user_id: UUID) -> User:
        user = self.repository.get_by_id(user_id)

        if not user:
            raise NotFoundError('User not found')

        return user

    def get_users(self) -> list[User]:
        return self.repository.get_all()

    def get_alumni(self) -> list[User]:
        return self.repository.get_alumni()

    def update_user(
        self, user_id: UUID, data: UserUpdate, profile_image_url: str | None = None
    ) -> User:
        user = self.get_user(user_id)

        if data.email is not None and data.email != user.email:
            existing_user = self.repository.get_by_email(data.email)
            if existing_user:
                raise ConflictError('Email already registered')
            user.email = data.email

        if data.cpf is not None and data.cpf != user.cpf:
            existing_cpf = self.repository.get_by_cpf(data.cpf)
            if existing_cpf:
                raise ConflictError('CPF already registered')
            user.cpf = data.cpf

        if data.name is not None:
            user.name = data.name
        if data.phone is not None:
            user.phone = data.phone
        if data.birth_date is not None:
            user.birth_date = data.birth_date
        if data.password is not None:
            user.password = hash_password(data.password)
        if data.status is not None:
            user.status = data.status
        if data.role is not None:
            user.role = data.role
        if profile_image_url is not None:
            user.profile_image = profile_image_url

        return self.repository.update(user)

    def delete_user(self, user_id: UUID) -> None:
        user = self.get_user(user_id)
        self.repository.delete(user)

    def authenticate_user(self, email: str, password: str) -> User:
        user = self.repository.get_by_email(email)
        if not user or not verify_password(password, user.password):
            raise UnauthorizedError('Invalid email or password')
        return user
