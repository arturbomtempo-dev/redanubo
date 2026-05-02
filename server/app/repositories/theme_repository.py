from datetime import datetime
from uuid import UUID

from datetime import date

from sqlalchemy.orm import Session

from app.models.theme import MotivationalText, Theme, ThemeAxis


class ThemeRepository:
    """Repository for Theme database operations."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, theme_id: UUID, only_active: bool = False) -> Theme | None:
        query = self.db.query(Theme).filter(Theme.id == theme_id)
        if only_active:
            query = query.filter(Theme.is_active.is_(True))
        return query.first()

    def get_all(
        self,
        active_only: bool | None = None,
        week_number: int | None = None,
        release_date_from: date | None = None,
        release_date_to: date | None = None,
        due_date_from: date | None = None,
        due_date_to: date | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> list[Theme]:
        query = self.db.query(Theme)
        if active_only is not None:
            query = query.filter(Theme.is_active.is_(active_only))
        if week_number is not None:
            query = query.filter(Theme.week_number == week_number)
        if release_date_from is not None:
            query = query.filter(Theme.release_date >= release_date_from)
        if release_date_to is not None:
            query = query.filter(Theme.release_date <= release_date_to)
        if due_date_from is not None:
            query = query.filter(Theme.due_date >= due_date_from)
        if due_date_to is not None:
            query = query.filter(Theme.due_date <= due_date_to)

        offset = (page - 1) * page_size
        return (
            query.order_by(Theme.release_date.desc(), Theme.created_at.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )

    def get_themes_with_corrected_essays(self) -> list[Theme]:
        """Return themes that have at least one essay submitted for correction."""
        from app.models.enums import EssayStatus
        from app.models.essay import Essay

        return (
            self.db.query(Theme)
            .join(Essay, Essay.theme_id == Theme.id)
            .filter(Essay.status.in_([EssayStatus.UNDER_REVIEW, EssayStatus.CORRECTED]))
            .distinct()
            .order_by(Theme.created_at.desc())
            .all()
        )

    def all_submitted_essays_corrected(self, theme_id: UUID) -> bool:
        """Check if every essay submitted for a theme has status CORRECTED.

        Returns False when there are no submitted essays at all, or when at
        least one essay still has status UNDER_REVIEW (waiting for the worker).
        """
        from app.models.enums import EssayStatus
        from app.models.essay import Essay

        submitted = (
            self.db.query(Essay)
            .filter(
                Essay.theme_id == theme_id,
                Essay.status.in_([EssayStatus.UNDER_REVIEW, EssayStatus.CORRECTED]),
            )
            .all()
        )
        if not submitted:
            return False
        return all(e.status == EssayStatus.CORRECTED for e in submitted)

    def create(self, theme: Theme) -> Theme:
        self.db.add(theme)
        self.db.flush()
        return theme

    def add_axis(self, theme_id: UUID, axis_id: UUID) -> None:
        """Link an axis to a theme via the theme_axes join table."""
        link = ThemeAxis(theme_id=theme_id, axis_id=axis_id)
        self.db.add(link)

    def replace_axes(self, theme_id: UUID, axis_ids: list[UUID]) -> None:
        self.db.query(ThemeAxis).filter(ThemeAxis.theme_id == theme_id).delete()
        for axis_id in axis_ids:
            self.db.add(ThemeAxis(theme_id=theme_id, axis_id=axis_id))

    def add_motivational_text(self, text: MotivationalText) -> None:
        self.db.add(text)

    def commit_and_refresh(self, theme: Theme) -> Theme:
        self.db.commit()
        self.db.refresh(theme)
        return theme

    def update(self, theme: Theme) -> Theme:
        self.db.commit()
        self.db.refresh(theme)
        return theme

    def delete(self, theme: Theme) -> None:
        self.db.query(ThemeAxis).filter(ThemeAxis.theme_id == theme.id).delete()
        self.db.query(MotivationalText).filter(
            MotivationalText.theme_id == theme.id
        ).delete()
        self.db.delete(theme)
        self.db.commit()

    def get_axes(self, theme_id: UUID):
        """Return axis UUIDs linked to a theme."""
        return self.db.query(ThemeAxis).filter(ThemeAxis.theme_id == theme_id).all()

    def get_motivational_text_by_id(
        self, text_id: UUID, theme_id: UUID
    ) -> MotivationalText | None:
        return (
            self.db.query(MotivationalText)
            .filter(
                MotivationalText.id == text_id, MotivationalText.theme_id == theme_id
            )
            .first()
        )

    def delete_motivational_texts_by_ids(
        self, theme_id: UUID, text_ids: list[UUID]
    ) -> None:
        if not text_ids:
            return
        (
            self.db.query(MotivationalText)
            .filter(
                MotivationalText.theme_id == theme_id,
                MotivationalText.id.in_(text_ids),
            )
            .delete(synchronize_session=False)
        )

    def get_motivational_texts_by_theme_id(
        self, theme_id: UUID
    ) -> list[MotivationalText]:
        return (
            self.db.query(MotivationalText)
            .filter(MotivationalText.theme_id == theme_id)
            .order_by(MotivationalText.id.asc())
            .all()
        )

    def has_unreleased_corrected_essays(self, theme_id: UUID) -> bool:
        """Check if the theme has CORRECTED essays without results_released_at.

        Returns True when at least one corrected essay has not been included
        in any release yet (i.e. submitted after the last release or never
        released at all).
        """
        from app.models.enums import EssayStatus
        from app.models.essay import Essay

        return (
            self.db.query(Essay)
            .filter(
                Essay.theme_id == theme_id,
                Essay.status == EssayStatus.CORRECTED,
                Essay.results_released_at.is_(None),
            )
            .first()
            is not None
        )

    def release_corrected_essays(self, theme_id: UUID, released_at: datetime) -> int:
        """Stamp results_released_at on all CORRECTED essays for a theme
        that have not been released yet.

        Returns the number of essays released.
        """
        from app.models.enums import EssayStatus
        from app.models.essay import Essay

        count = (
            self.db.query(Essay)
            .filter(
                Essay.theme_id == theme_id,
                Essay.status == EssayStatus.CORRECTED,
                Essay.results_released_at.is_(None),
            )
            .update(
                {Essay.results_released_at: released_at},
                synchronize_session='fetch',
            )
        )
        self.db.commit()
        return count
