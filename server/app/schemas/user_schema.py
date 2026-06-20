from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator

from app.models.enums import UserRole, UserStatus
from app.utils.validators import (
    validate_cpf_format,
    validate_name,
    validate_password_strength,
    validate_phone_format,
)


class UserBase(BaseModel):
    """
    Base schema with common user fields.
    """

    name: str
    email: EmailStr
    cpf: str | None = None
    phone: str | None = None
    birth_date: date | None = None
    role: UserRole


class UserCreate(UserBase):
    """
    Schema for creating a new user with password.
    """

    password: str

    @field_validator('name')
    @classmethod
    def validate_name_field(cls, v: str) -> str:
        """
        Validate name length and format
        """
        is_valid, error_msg = validate_name(v)
        if not is_valid:
            raise ValueError(error_msg)
        return v

    @field_validator('password')
    @classmethod
    def validate_password_field(cls, v: str) -> str:
        """
        Validate password strength
        """
        is_valid, error_msg = validate_password_strength(v)
        if not is_valid:
            raise ValueError(error_msg)
        return v

    @field_validator('email')
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        return v.lower().strip()

    @field_validator('cpf')
    @classmethod
    def validate_cpf_field(cls, v: str | None) -> str | None:
        if v is not None:
            is_valid, error_msg = validate_cpf_format(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v

    @field_validator('phone')
    @classmethod
    def validate_phone_field(cls, v: str | None) -> str | None:
        if v is not None:
            is_valid, error_msg = validate_phone_format(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v


class UserUpdate(BaseModel):
    """
    Schema for updating user information via PATCH.
    All fields are optional - only provided fields will be updated.
    Supports updating: personal data, password, status, and role.
    """

    name: str | None = None
    email: EmailStr | None = None
    cpf: str | None = None
    phone: str | None = None
    birth_date: date | None = None
    password: str | None = None
    status: UserStatus | None = None
    role: UserRole | None = None

    @field_validator('name')
    @classmethod
    def validate_name_field(cls, v: str | None) -> str | None:
        """Validate name if provided"""
        if v is not None:
            is_valid, error_msg = validate_name(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v

    @field_validator('password')
    @classmethod
    def validate_password_field(cls, v: str | None) -> str | None:
        """Validate password strength if provided"""
        if v is not None:
            is_valid, error_msg = validate_password_strength(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v

    @field_validator('email')
    @classmethod
    def normalize_email(cls, v: EmailStr | None) -> EmailStr | None:
        if v is None:
            return None
        return EmailStr(v.lower().strip())

    @field_validator('cpf')
    @classmethod
    def validate_cpf_field(cls, v: str | None) -> str | None:
        if v is not None:
            is_valid, error_msg = validate_cpf_format(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v

    @field_validator('phone')
    @classmethod
    def validate_phone_field(cls, v: str | None) -> str | None:
        if v is not None:
            is_valid, error_msg = validate_phone_format(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v


class UserResponse(BaseModel):
    """
    Schema for single user response.
    """

    id: UUID
    name: str
    email: EmailStr
    role: UserRole
    status: UserStatus
    profile_image: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    """
    Schema for user in list responses.
    """

    id: UUID
    name: str
    email: EmailStr
    role: UserRole
    status: UserStatus
    profile_image: str | None = None
    testimonial_request_sent_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class AlumniBroadcastResponse(BaseModel):
    """
    Schema for the result of an alumni email broadcast.
    """

    sent: int
    total: int
