from uuid import UUID

from sqlalchemy.orm import Session

from app.exceptions.base import DomainValidationError, NotFoundError
from app.models.competency_observation import CompetencyObservation
from app.models.competency_score import CompetencyScore
from app.models.enums import EssayStatus
from app.models.essay import Essay
from app.models.essay_correction import EssayCorrection
from app.models.theme import Theme
from app.repositories.essay_repository import EssayRepository
from app.repositories.theme_repository import ThemeRepository
from app.repositories.user_repository import UserRepository
from app.schemas.essay_schema import (
    EssayCreateFromTranscription,
    EssayDraftCreate,
    EssayTranscriptionUpdate,
)


class EssayService:
    """
    Service for managing essay lifecycle:
    save transcription → user editing → submit for correction.
    """

    def __init__(self, db: Session):
        self.repository = EssayRepository(db)
        self.user_repository = UserRepository(db)
        self.theme_repository = ThemeRepository(db)

    def create_from_transcription(self, data: EssayCreateFromTranscription) -> Essay:
        """
        Persist a new essay record from a transcription result.

        Validates that user_id and theme_id exist when provided.
        The essay is created with status SUBMITTED, meaning the transcription is
        saved and ready for the user to review or send directly to correction.
        The transcription column uses PostgreSQL TEXT (no length limit), so full
        essays with paragraphs, accented characters and line breaks are stored as-is.
        """
        if data.user_id is not None:
            if not self.user_repository.get_by_id(data.user_id):
                raise NotFoundError(f'User {data.user_id} not found')

        if data.theme_id is not None:
            if not self.theme_repository.get_by_id(data.theme_id):
                raise NotFoundError(f'Theme {data.theme_id} not found')
        essay = Essay(
            user_id=data.user_id,
            theme_id=data.theme_id,
            photo_url=data.photo_url,
            transcription=data.transcription,
            status=EssayStatus.SUBMITTED,
        )
        return self.repository.create(essay)

    def create_draft(self, data: EssayDraftCreate) -> Essay:
        """
        Create an essay draft without transcription text.

        Used when automatic transcription fails and the user needs to type
        the essay manually on the review page.
        """
        if data.user_id is not None:
            if not self.user_repository.get_by_id(data.user_id):
                raise NotFoundError(f'User {data.user_id} not found')

        if data.theme_id is not None:
            if not self.theme_repository.get_by_id(data.theme_id):
                raise NotFoundError(f'Theme {data.theme_id} not found')

        essay = Essay(
            user_id=data.user_id,
            theme_id=data.theme_id,
            photo_url=data.photo_url,
            transcription=None,
            status=EssayStatus.SUBMITTED,
        )
        return self.repository.create(essay)

    def get_essay(self, essay_id: UUID) -> Essay:
        """Get an essay by ID or raise 404."""
        essay = self.repository.get_by_id(essay_id)
        if not essay:
            raise NotFoundError('Essay not found')
        return essay

    def get_essays_by_user(self, user_id: UUID) -> list[Essay]:
        """Return all essays belonging to a user."""
        return self.repository.get_all_by_user(user_id)

    def get_student_essays(self, user_id: UUID) -> list[dict]:
        """Return essays for a student with theme title, ordered by most recent."""
        db = self.repository.db
        rows = (
            db.query(Essay, Theme.title)
            .outerjoin(Theme, Essay.theme_id == Theme.id)
            .filter(Essay.user_id == user_id)
            .order_by(Essay.submitted_at.desc())
            .all()
        )
        return [
            {
                'id': str(essay.id),
                'theme_id': str(essay.theme_id) if essay.theme_id else None,
                'theme_title': theme_title,
                'status': essay.status.value,
                'submitted_at': essay.submitted_at.isoformat()
                if essay.submitted_at
                else None,
                'results_released_at': essay.results_released_at.isoformat()
                if essay.results_released_at
                else None,
            }
            for essay, theme_title in rows
        ]

    def get_essays_all(self) -> list[Essay]:
        """Return all essays ordered by submission date (most recent first)."""
        essays = self.repository.get_all()
        return sorted(essays, key=lambda e: e.submitted_at, reverse=True)

    def update_transcription(
        self, essay_id: UUID, data: EssayTranscriptionUpdate
    ) -> Essay:
        """
        Update the transcription text of a SUBMITTED essay.

        Only essays with status SUBMITTED can be edited. Once an essay has been
        submitted for correction (UNDER_REVIEW) the text is locked to ensure
        correction results are consistent with the text that was evaluated.
        """
        essay = self.get_essay(essay_id)

        if essay.status != EssayStatus.SUBMITTED:
            raise DomainValidationError(
                'Only SUBMITTED essays can have their transcription edited. '
                f'Current status: {essay.status.value}',
                status_code=409,
            )

        essay.transcription = data.transcription
        return self.repository.update(essay)

    def submit_for_correction(self, essay_id: UUID) -> Essay:
        """
        Mark an essay as UNDER_REVIEW, making the transcription immutable.

        This is the action that signals the competency evaluation pipeline
        that the essay text is final and ready to be scored.
        The correction agents will read essay.transcription as their input.
        """
        essay = self.get_essay(essay_id)

        if essay.status != EssayStatus.SUBMITTED:
            raise DomainValidationError(
                'Only essays with status SUBMITTED can be submitted for correction. '
                f'Current status: {essay.status.value}',
                status_code=409,
            )

        transcription = (essay.transcription or '').strip()
        if not transcription:
            raise DomainValidationError(
                'Cannot submit an essay without transcription text.',
                status_code=422,
            )
        if len(transcription) < 100:
            raise DomainValidationError(
                'A redação precisa ter no mínimo 100 caracteres para ser '
                'enviada para correção.',
                status_code=422,
            )

        return self.repository.update_status(essay, EssayStatus.UNDER_REVIEW)

    def get_student_dashboard(self, user_id: UUID) -> dict:
        """
        Return dashboard data for a student, considering ONLY essays whose
        results_released_at is set (i.e. results have been released by staff).

        This prevents the student from seeing scores for essays not yet released.
        """
        db = self.repository.db

        released_essays = (
            db.query(Essay, Theme.title)
            .outerjoin(Theme, Essay.theme_id == Theme.id)
            .filter(
                Essay.user_id == user_id,
                Essay.results_released_at.isnot(None),
            )
            .order_by(Essay.results_released_at.asc())
            .all()
        )

        if not released_essays:
            return {
                'total_released': 0,
                'average_score': None,
                'best_score': None,
                'essays_over_time': [],
                'competency_averages': {},
            }

        essay_ids = [essay.id for essay, _ in released_essays]

        corrections = (
            db.query(EssayCorrection)
            .filter(EssayCorrection.essay_id.in_(essay_ids))
            .all()
        )
        correction_by_essay = {c.essay_id: c for c in corrections}

        correction_ids = [c.id for c in corrections]
        scores = (
            db.query(CompetencyScore)
            .filter(CompetencyScore.correction_id.in_(correction_ids))
            .all()
        )
        scores_by_correction: dict = {}
        for s in scores:
            scores_by_correction.setdefault(s.correction_id, []).append(s)

        essays_over_time = []
        all_total_scores = []
        competency_buckets: dict[str, list[int]] = {}

        for idx, (essay, theme_title) in enumerate(released_essays, start=1):
            correction = correction_by_essay.get(essay.id)
            total_score = correction.total_score if correction else None
            if total_score is None and correction:
                total_score = (
                    sum(
                        cs.score or 0
                        for cs in scores_by_correction.get(correction.id, [])
                    )
                    or None
                )

            if total_score is not None:
                all_total_scores.append(total_score)

            competency_scores_for_essay: dict[str, int | None] = {}
            if correction:
                for cs in scores_by_correction.get(correction.id, []):
                    competency_scores_for_essay[cs.competency_code] = cs.score
                    if cs.score is not None:
                        competency_buckets.setdefault(cs.competency_code, []).append(
                            cs.score
                        )

            essays_over_time.append(
                {
                    'index': idx,
                    'essay_id': str(essay.id),
                    'theme_title': theme_title or 'Sem tema',
                    'total_score': total_score,
                    'released_at': essay.results_released_at.isoformat()
                    if essay.results_released_at
                    else None,
                    'competency_scores': competency_scores_for_essay,
                }
            )

        competency_averages = {
            code: round(sum(vals) / len(vals)) if vals else None
            for code, vals in competency_buckets.items()
        }

        return {
            'total_released': len(released_essays),
            'average_score': round(sum(all_total_scores) / len(all_total_scores))
            if all_total_scores
            else None,
            'best_score': max(all_total_scores) if all_total_scores else None,
            'essays_over_time': essays_over_time,
            'competency_averages': competency_averages,
        }

    def get_correction_results(self, essay_id: UUID) -> list[dict]:
        essay = self.get_essay(essay_id)
        db = self.repository.db

        correction = (
            db.query(EssayCorrection)
            .filter(EssayCorrection.essay_id == essay.id)
            .first()
        )
        if not correction:
            return []

        scores = (
            db.query(CompetencyScore)
            .filter(CompetencyScore.correction_id == correction.id)
            .order_by(CompetencyScore.competency_code.asc())
            .all()
        )

        competency_titles = {
            'C1': 'Norma padrão da língua escrita',
            'C2': 'Compreensão da proposta',
            'C3': 'Projeto de texto',
            'C4': 'Coesão e mecanismos linguísticos',
            'C5': 'Proposta de intervenção',
        }

        return [
            {
                'competency_code': s.competency_code,
                'title': competency_titles.get(s.competency_code, s.competency_code),
                'score': s.score,
                'comment': s.comment,
                'competency_score_id': str(s.id),
                'details': [
                    obs.content
                    for obs in (
                        db.query(CompetencyObservation)
                        .filter(CompetencyObservation.competency_score_id == s.id)
                        .order_by(CompetencyObservation.order_index.asc())
                        .all()
                    )
                ],
            }
            for s in scores
        ]
