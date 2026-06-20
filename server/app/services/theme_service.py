import uuid
from datetime import date, datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.exceptions.base import DomainValidationError, NotFoundError
from app.models.enums import UserRole
from app.models.theme import MotivationalText, Theme
from app.repositories.axis_repository import AxisRepository
from app.repositories.theme_repository import ThemeRepository
from app.repositories.user_repository import UserRepository
from app.schemas.theme_schema import (
    AxisResponse,
    MotivationalTextResponse,
    ThemeCreate,
    ThemeReleaseStatusResponse,
    ThemeResponse,
    ThemeStatusUpdate,
    ThemeUpdate,
)
from app.services.notification_service import NotificationService

SAO_PAULO_TZ = timezone(timedelta(hours=-3))


def _build_theme_response(
    theme: Theme, theme_repo: ThemeRepository, axis_repo: AxisRepository
) -> ThemeResponse:
    """Assemble ThemeResponse by fetching related axes and motivational texts."""
    theme_axis_links = theme_repo.get_axes(theme.id)
    axes = []
    for link in theme_axis_links:
        row = axis_repo.get_by_id(link.axis_id)
        if row:
            axis_obj, count = row
            axes.append(
                AxisResponse(id=axis_obj.id, title=axis_obj.title, theme_count=count)
            )

    motivational_texts = [
        MotivationalTextResponse.model_validate(t)
        for t in theme_repo.db.query(MotivationalText)
        .filter(MotivationalText.theme_id == theme.id)
        .all()
    ]

    return ThemeResponse(
        id=theme.id,
        title=theme.title,
        week_number=theme.week_number,
        release_date=theme.release_date,
        due_date=theme.due_date,
        is_active=theme.is_active,
        user_id=theme.user_id,
        video_url=getattr(theme, 'video_url', None),
        created_at=theme.created_at,
        updated_at=theme.updated_at,
        axes=axes,
        motivational_texts=motivational_texts,
        results_released_at=theme.results_released_at,
        released_by_user_id=theme.released_by_user_id,
    )


class ThemeService:
    """
    Service for theme lifecycle management.

    Handles creation with axes and motivational texts, retrieval, update and deletion.
    """

    def __init__(self, db: Session):
        self.db = db
        self.repository = ThemeRepository(db)
        self.axis_repository = AxisRepository(db)
        self.user_repository = UserRepository(db)
        self.notification_service = NotificationService(db)

    @staticmethod
    def _validate_date_range(release_date: date, due_date: date) -> None:
        if release_date > due_date:
            raise DomainValidationError(
                'release_date must be less than or equal to due_date.'
            )

    def _validate_axes(self, axis_ids: list[UUID]) -> list[UUID]:
        deduplicated = list(dict.fromkeys(axis_ids))
        for axis_id in deduplicated:
            if not self.axis_repository.get_by_id(axis_id):
                raise NotFoundError(f'Axis {axis_id} not found')
        return deduplicated

    def create_theme(self, data: ThemeCreate) -> ThemeResponse:
        """
        Create a new theme, optionally linking axes and motivational texts.

        Validates that all provided axis_ids and user_id actually exist before
        persisting to avoid orphaned FK references.
        """
        if data.user_id is not None:
            if not self.user_repository.get_by_id(data.user_id):
                raise NotFoundError(f'User {data.user_id} not found')

        axis_ids = self._validate_axes(data.axis_ids)
        self._validate_date_range(data.release_date, data.due_date)

        theme = Theme(
            id=uuid.uuid4(),
            title=data.title,
            week_number=data.week_number,
            release_date=data.release_date,
            due_date=data.due_date,
            is_active=data.is_active,
            user_id=data.user_id,
            video_url=data.video_url,
        )
        self.repository.create(theme)

        for axis_id in axis_ids:
            self.repository.add_axis(theme.id, axis_id)

        for text_data in data.motivational_texts:
            text = MotivationalText(
                id=uuid.uuid4(),
                theme_id=theme.id,
                title=text_data.title,
                content=text_data.content,
                kind=text_data.kind,
                image_url=text_data.image_url,
            )
            self.repository.add_motivational_text(text)

        self.repository.commit_and_refresh(theme)
        return _build_theme_response(theme, self.repository, self.axis_repository)

    def get_theme(self, theme_id: UUID, only_active: bool = False) -> ThemeResponse:
        theme = self.repository.get_by_id(theme_id, only_active=only_active)
        if not theme:
            raise NotFoundError('Theme not found')
        return _build_theme_response(theme, self.repository, self.axis_repository)

    def get_themes(
        self,
        current_user_role: UserRole,
        active_only: bool | None = None,
        week_number: int | None = None,
        release_date_from: date | None = None,
        release_date_to: date | None = None,
        due_date_from: date | None = None,
        due_date_to: date | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> list[ThemeResponse]:
        effective_active_only = active_only
        if current_user_role in {UserRole.STUDENT, UserRole.ALUMNI}:
            effective_active_only = True

        themes = self.repository.get_all(
            active_only=effective_active_only,
            week_number=week_number,
            release_date_from=release_date_from,
            release_date_to=release_date_to,
            due_date_from=due_date_from,
            due_date_to=due_date_to,
            page=page,
            page_size=page_size,
        )
        return [
            _build_theme_response(t, self.repository, self.axis_repository)
            for t in themes
        ]

    def update_theme(self, theme_id: UUID, data: ThemeUpdate) -> ThemeResponse:
        """Partially update a theme, including axes and motivational texts."""
        theme = self.repository.get_by_id(theme_id)
        if not theme:
            raise NotFoundError('Theme not found')

        if data.user_id is not None and not self.user_repository.get_by_id(
            data.user_id
        ):
            raise NotFoundError(f'User {data.user_id} not found')

        if data.title is not None:
            theme.title = data.title
        if data.week_number is not None:
            theme.week_number = data.week_number
        if data.is_active is not None:
            theme.is_active = data.is_active
        if data.user_id is not None:
            theme.user_id = data.user_id
        if data.video_url is not None:
            theme.video_url = data.video_url

        next_release_date = (
            data.release_date if data.release_date is not None else theme.release_date
        )
        next_due_date = data.due_date if data.due_date is not None else theme.due_date
        self._validate_date_range(next_release_date, next_due_date)

        if data.release_date is not None:
            theme.release_date = data.release_date
        if data.due_date is not None:
            theme.due_date = data.due_date

        if data.axis_ids is not None:
            axis_ids = self._validate_axes(data.axis_ids)
            self.repository.replace_axes(theme.id, axis_ids)

        if data.motivational_texts_ops is not None:
            for text_id in data.motivational_texts_ops.delete_ids:
                existing_text = self.repository.get_motivational_text_by_id(
                    text_id, theme.id
                )
                if not existing_text:
                    raise NotFoundError(
                        f'Motivational text {text_id} not found for this theme'
                    )

            self.repository.delete_motivational_texts_by_ids(
                theme.id, data.motivational_texts_ops.delete_ids
            )

            for text_update in data.motivational_texts_ops.update:
                existing_text = self.repository.get_motivational_text_by_id(
                    text_update.id, theme.id
                )
                if not existing_text:
                    raise NotFoundError(
                        f'Motivational text {text_update.id} not found for this theme'
                    )
                if text_update.title is not None:
                    existing_text.title = text_update.title
                if text_update.content is not None:
                    existing_text.content = text_update.content
                if text_update.kind is not None:
                    existing_text.kind = text_update.kind
                    existing_text.image_url = text_update.image_url

            for text_create in data.motivational_texts_ops.create:
                self.repository.add_motivational_text(
                    MotivationalText(
                        id=uuid.uuid4(),
                        theme_id=theme.id,
                        title=text_create.title,
                        content=text_create.content,
                        kind=text_create.kind,
                        image_url=text_create.image_url,
                    )
                )

        self.repository.commit_and_refresh(theme)
        return _build_theme_response(theme, self.repository, self.axis_repository)

    def update_theme_status(
        self, theme_id: UUID, payload: ThemeStatusUpdate
    ) -> ThemeResponse:
        theme = self.repository.get_by_id(theme_id)
        if not theme:
            raise NotFoundError('Theme not found')
        theme.is_active = payload.is_active
        self.repository.commit_and_refresh(theme)
        return _build_theme_response(theme, self.repository, self.axis_repository)

    def delete_theme(self, theme_id: UUID) -> None:
        theme = self.repository.get_by_id(theme_id)
        if not theme:
            raise NotFoundError('Theme not found')
        self.repository.delete(theme)

    def get_themes_release_status(self) -> list[ThemeReleaseStatusResponse]:
        """Return themes that have corrected essays, with their release status.

        ``has_pending_release`` is True when the theme has CORRECTED essays
        whose ``results_released_at`` is still NULL — meaning they were
        submitted (and corrected) after the last release, or the theme was
        never released at all.
        """
        themes = self.repository.get_themes_with_corrected_essays()
        return [
            ThemeReleaseStatusResponse(
                id=t.id,
                title=t.title,
                reference_week=str(t.week_number),
                results_released_at=t.results_released_at,
                released_by_user_id=t.released_by_user_id,
                all_corrected=self.repository.all_submitted_essays_corrected(t.id),
                has_pending_release=(
                    self.repository.has_unreleased_corrected_essays(t.id)
                ),
            )
            for t in themes
        ]

    def release_results(
        self, theme_id: UUID, staff_user_id: UUID
    ) -> ThemeReleaseStatusResponse:
        """Release correction results for a theme so students can view them.

        Stamps ``results_released_at`` on each CORRECTED essay that has not
        been released yet. This allows multiple releases for the same theme:
        if new essays are submitted and corrected after a previous release,
        the employee can release again and only the new essays get stamped.

        Students whose essays were already released keep seeing their results.
        """
        theme = self.repository.get_by_id(theme_id)
        if not theme:
            raise NotFoundError('Theme not found')

        if not self.repository.all_submitted_essays_corrected(theme_id):
            raise DomainValidationError(
                'Cannot release results: not all submitted essays have been '
                'corrected yet. Wait for the correction worker to finish.',
                status_code=409,
            )

        if not self.repository.has_unreleased_corrected_essays(theme_id):
            raise DomainValidationError(
                'All corrected essays for this theme have already been released.',
                status_code=409,
            )

        now = datetime.now(SAO_PAULO_TZ)
        self.repository.release_corrected_essays(theme_id, now)

        theme.results_released_at = now
        theme.released_by_user_id = staff_user_id
        self.repository.update(theme)

        self.notification_service.notify_results_released(
            theme_id=str(theme_id),
            theme_title=theme.title,
            released_at=now,
        )

        return ThemeReleaseStatusResponse(
            id=theme.id,
            title=theme.title,
            reference_week=str(theme.week_number),
            results_released_at=theme.results_released_at,
            released_by_user_id=theme.released_by_user_id,
            all_corrected=True,
            has_pending_release=False,
        )

    def bulk_release_results(
        self, theme_ids: list[UUID], staff_user_id: UUID
    ) -> list[ThemeReleaseStatusResponse]:
        """Release correction results for multiple themes at once.

        Skips themes whose essays are not all corrected or that have no
        unreleased corrected essays.
        """
        released = []
        now = datetime.now(SAO_PAULO_TZ)

        for theme_id in theme_ids:
            theme = self.repository.get_by_id(theme_id)
            if not theme:
                raise NotFoundError(f'Theme {theme_id} not found')

            if not self.repository.all_submitted_essays_corrected(theme_id):
                continue

            if not self.repository.has_unreleased_corrected_essays(theme_id):
                continue

            self.repository.release_corrected_essays(theme_id, now)

            theme.results_released_at = now
            theme.released_by_user_id = staff_user_id
            self.repository.update(theme)

            self.notification_service.notify_results_released(
                theme_id=str(theme_id),
                theme_title=theme.title,
                released_at=now,
            )

            released.append(
                ThemeReleaseStatusResponse(
                    id=theme.id,
                    title=theme.title,
                    reference_week=str(theme.week_number),
                    results_released_at=theme.results_released_at,
                    released_by_user_id=theme.released_by_user_id,
                    all_corrected=True,
                    has_pending_release=False,
                )
            )

        return released

    def check_results_released(self, theme_id: UUID) -> bool:
        """Check if results have been released for a specific theme.

        .. deprecated::
            Kept for backward compatibility. The student-facing check now
            uses the essay-level ``results_released_at`` field instead.
        """
        theme = self.repository.get_by_id(theme_id)
        if not theme:
            raise NotFoundError('Theme not found')
        return theme.results_released_at is not None
