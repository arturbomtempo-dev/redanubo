from uuid import UUID

from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.user import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: UUID) -> User | None:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> User | None:
        return self.db.query(User).filter(User.email == email).first()

    def get_by_cpf(self, cpf: str) -> User | None:
        return self.db.query(User).filter(User.cpf == cpf).first()

    def get_all(self) -> list[User]:
        return self.db.query(User).all()

    def get_alumni(self) -> list[User]:
        return self.db.query(User).filter(User.role == UserRole.ALUMNI).all()

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update(self, user: User) -> User:
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        self.db.delete(user)
        self.db.commit()
