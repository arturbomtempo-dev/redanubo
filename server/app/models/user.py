import uuid

from sqlalchemy import Column, Date, DateTime, Enum, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base
from app.models.enums import UserRole, UserStatus


class User(Base):
    """
    User model representing a user in the RedaNubo platform.

    Fields:
    - id: UUID primary key, auto-generated
    - name: User's full name
    - email: Unique email address for authentication
    - password: Hashed password
    - cpf: Optional CPF (Brazilian taxpayer ID)
    - phone: Optional phone number
    - birth_date: Optional birth date
    - role: User's role in the system (STUDENT, TEACHER, STAFF, ALUMNI)
    - status: User's current status (ACTIVE, INACTIVE, PENDING_APPROVAL)
    - profile_image: URL to profile image stored in Cloudinary
    - created_at: Account creation timestamp
    """

    __tablename__ = 'users'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(150), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)

    cpf = Column(String(14), nullable=True)
    phone = Column(String(20), nullable=True)
    birth_date = Column(Date, nullable=True)

    role = Column(Enum(UserRole), nullable=False)
    status = Column(Enum(UserStatus), default=UserStatus.PENDING_APPROVAL)

    profile_image = Column(String(500), nullable=True)
    testimonial_request_sent_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    prompt_versions = relationship('Prompt', back_populates='author')
