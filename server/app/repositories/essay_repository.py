from uuid import UUID

from sqlalchemy.orm import Session

from app.models.enums import EssayStatus
from app.models.essay import Essay


class EssayRepository:
    """
    Repository for handling Essay database operations.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, essay_id: UUID) -> Essay | None:
        """Get an essay by UUID primary key."""
        return self.db.query(Essay).filter(Essay.id == essay_id).first()

    def get_all_by_user(self, user_id: UUID) -> list[Essay]:
        """Get all essays belonging to a specific user."""
        return self.db.query(Essay).filter(Essay.user_id == user_id).all()

    def get_all(self) -> list[Essay]:
        """Get all essays in the system."""
        return self.db.query(Essay).all()

    def create(self, essay: Essay) -> Essay:
        """Persist a new essay record."""
        self.db.add(essay)
        self.db.commit()
        self.db.refresh(essay)
        return essay

    def update(self, essay: Essay) -> Essay:
        """Persist changes to an existing essay record."""
        self.db.commit()
        self.db.refresh(essay)
        return essay

    def update_status(self, essay: Essay, new_status: EssayStatus) -> Essay:
        """Update only the status field of an essay."""
        essay.status = new_status
        self.db.commit()
        self.db.refresh(essay)
        return essay
