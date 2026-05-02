from sqlalchemy import func, select, text
from sqlalchemy.orm import Session, joinedload

from app.models.enums import CompetencyCode
from app.models.prompt import Prompt


class PromptRepository:
    """Repository for prompt versioning and retrieval operations."""

    def __init__(self, db: Session):
        self.db = db

    def get_active_by_competency_code(self, code: CompetencyCode) -> Prompt | None:
        return (
            self.db.query(Prompt)
            .options(joinedload(Prompt.author))
            .filter(Prompt.competency_code == code, Prompt.is_active.is_(True))
            .order_by(Prompt.version.desc())
            .first()
        )

    def list_active_versions(self) -> list[Prompt]:
        return (
            self.db.query(Prompt)
            .options(joinedload(Prompt.author))
            .filter(Prompt.is_active.is_(True))
            .order_by(Prompt.competency_code.asc(), Prompt.version.desc())
            .all()
        )

    def get_by_id(self, prompt_id) -> Prompt | None:
        return (
            self.db.query(Prompt)
            .options(joinedload(Prompt.author))
            .filter(Prompt.id == prompt_id)
            .first()
        )

    def get_latest_version_number(self, code: CompetencyCode) -> int:
        latest = (
            self.db.query(Prompt)
            .filter(Prompt.competency_code == code)
            .order_by(Prompt.version.desc())
            .first()
        )
        return latest.version if latest else 0

    def get_latest_version_number_locked(self, code: CompetencyCode) -> int:
        """Return latest version while holding a transaction-scoped lock."""
        statement = select(func.max(Prompt.version)).where(
            Prompt.competency_code == code
        )
        latest = self.db.execute(statement).scalar_one_or_none()
        return int(latest) if latest is not None else 0

    def lock_competency_versioning(self, code: CompetencyCode) -> None:
        """Serialize versioning operations per competency in PostgreSQL."""
        lock_key = f'prompts:{code.value}'
        self.db.execute(
            text('SELECT pg_advisory_xact_lock(hashtext(:lock_key))'),
            {'lock_key': lock_key},
        )

    def deactivate_active_by_competency(self, code: CompetencyCode) -> None:
        (
            self.db.query(Prompt)
            .filter(Prompt.competency_code == code, Prompt.is_active.is_(True))
            .update({'is_active': False}, synchronize_session=False)
        )

    def list_history_by_competency(
        self, code: CompetencyCode, page: int, page_size: int
    ) -> tuple[list[Prompt], int]:
        base_query = self.db.query(Prompt).filter(Prompt.competency_code == code)
        total = base_query.count()
        offset = (page - 1) * page_size
        items = (
            base_query.options(joinedload(Prompt.author))
            .order_by(Prompt.version.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )
        return items, total

    def create(self, prompt: Prompt) -> Prompt:
        self.db.add(prompt)
        self.db.flush()
        return prompt

    def delete(self, prompt: Prompt) -> None:
        self.db.delete(prompt)

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()

    def refresh(self, prompt: Prompt) -> Prompt:
        self.db.refresh(prompt)
        return prompt
