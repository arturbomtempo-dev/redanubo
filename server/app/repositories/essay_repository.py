from uuid import UUID

from sqlalchemy.orm import Session

from app.models.enums import EssayStatus
from app.models.essay import Essay


class EssayRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, essay_id: UUID) -> Essay | None:
        return self.db.query(Essay).filter(Essay.id == essay_id).first()

    def get_all_by_user(self, user_id: UUID) -> list[Essay]:
        return self.db.query(Essay).filter(Essay.user_id == user_id).all()

    def get_all(self) -> list[Essay]:
        return self.db.query(Essay).all()

    def create(self, essay: Essay) -> Essay:
        self.db.add(essay)
        self.db.commit()
        self.db.refresh(essay)
        return essay

    def update(self, essay: Essay) -> Essay:
        self.db.commit()
        self.db.refresh(essay)
        return essay

    def update_status(self, essay: Essay, new_status: EssayStatus) -> Essay:
        essay.status = new_status
        self.db.commit()
        self.db.refresh(essay)
        return essay
