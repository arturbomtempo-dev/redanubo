from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.exceptions.base import NotFoundError
from app.models.competency_score import CompetencyScore
from app.models.essay import Essay
from app.models.essay_correction import EssayCorrection


class CompetencyScoreRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_or_create_correction(self, essay_id: UUID) -> EssayCorrection:
        essay = self.db.query(Essay).filter(Essay.id == essay_id).first()
        if not essay:
            raise NotFoundError(f'Essay {essay_id} not found')

        correction = (
            self.db.query(EssayCorrection)
            .filter(EssayCorrection.essay_id == essay_id)
            .first()
        )
        if correction:
            return correction

        correction = EssayCorrection(essay_id=essay_id)
        self.db.add(correction)
        self.db.commit()
        self.db.refresh(correction)
        return correction

    def create_competency_score(
        self,
        correction_id: UUID,
        competency_code: str,
        score: int | None,
        comment: str | None,
    ) -> CompetencyScore:
        competency_score = CompetencyScore(
            correction_id=correction_id,
            competency_code=competency_code,
            score=score,
            comment=comment,
        )
        self.db.add(competency_score)
        self.db.commit()
        self.db.refresh(competency_score)
        return competency_score

    def get_by_id(self, score_id: UUID) -> CompetencyScore | None:
        return (
            self.db.query(CompetencyScore)
            .filter(CompetencyScore.id == score_id)
            .first()
        )

    def update_score_and_comment(
        self,
        score: CompetencyScore,
        new_score: int | None,
        update_score: bool,
        new_comment: str | None,
        update_comment: bool,
    ) -> CompetencyScore:
        if update_score:
            score.score = new_score
        if update_comment:
            score.comment = new_comment
        self.db.commit()
        self.db.refresh(score)
        return score

    def recalculate_total_score(self, correction_id: UUID) -> int | None:
        result = (
            self.db.query(func.sum(CompetencyScore.score))
            .filter(
                CompetencyScore.correction_id == correction_id,
                CompetencyScore.score.isnot(None),
            )
            .scalar()
        )
        new_total = int(result) if result is not None else None

        correction = (
            self.db.query(EssayCorrection)
            .filter(EssayCorrection.id == correction_id)
            .first()
        )
        if correction:
            correction.total_score = new_total
            self.db.commit()

        return new_total
