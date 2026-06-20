from uuid import UUID

from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.user import User


class UserRepository:
    """
    Repository for handling User database operations
    """

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: UUID) -> User | None:
        """Get a user by UUID primary key"""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> User | None:
        """Get a user by email address"""
        return self.db.query(User).filter(User.email == email).first()

    def get_by_cpf(self, cpf: str) -> User | None:
        """Get a user by CPF"""
        return self.db.query(User).filter(User.cpf == cpf).first()

    def get_all(self) -> list[User]:
        """Get all users from the database"""
        return self.db.query(User).all()

    def get_alumni(self) -> list[User]:
        """Get all users with the ALUMNI role"""
        return self.db.query(User).filter(User.role == UserRole.ALUMNI).all()

    def create(self, user: User) -> User:
        """Create and persist a new user"""
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update(self, user: User) -> User:
        """Update and persist changes to an existing user"""
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        """Delete a user from the database"""
        self.db.delete(user)
        self.db.commit()
