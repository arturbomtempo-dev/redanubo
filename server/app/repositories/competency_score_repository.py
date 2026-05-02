from uuid import UUID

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
