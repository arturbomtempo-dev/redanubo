from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.competency_observation import CompetencyObservation


class CompetencyObservationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_observations(
        self, competency_score_id: UUID, contents: list[str]
    ) -> list[CompetencyObservation]:
        observations = [
            CompetencyObservation(
                competency_score_id=competency_score_id,
                content=content,
                order_index=i,
            )
            for i, content in enumerate(contents)
        ]
        if observations:
            self.db.add_all(observations)
            self.db.commit()
        return observations

    def get_by_competency_score_id(
        self, competency_score_id: UUID
    ) -> list[CompetencyObservation]:
        return (
            self.db.query(CompetencyObservation)
            .filter(CompetencyObservation.competency_score_id == competency_score_id)
            .order_by(CompetencyObservation.order_index.asc())
            .all()
        )

    def get_by_id(self, observation_id: UUID) -> CompetencyObservation | None:
        return (
            self.db.query(CompetencyObservation)
            .filter(CompetencyObservation.id == observation_id)
            .first()
        )

    def create_one(
        self, competency_score_id: UUID, content: str
    ) -> CompetencyObservation:
        max_index = (
            self.db.query(func.max(CompetencyObservation.order_index))
            .filter(CompetencyObservation.competency_score_id == competency_score_id)
            .scalar()
        )
        next_index = (max_index + 1) if max_index is not None else 0

        obs = CompetencyObservation(
            competency_score_id=competency_score_id,
            content=content,
            order_index=next_index,
        )
        self.db.add(obs)
        self.db.commit()
        self.db.refresh(obs)
        return obs

    def update(self, obs: CompetencyObservation, content: str) -> CompetencyObservation:
        obs.content = content
        self.db.commit()
        self.db.refresh(obs)
        return obs

    def delete(self, obs: CompetencyObservation) -> None:
        score_id = obs.competency_score_id
        self.db.delete(obs)
        self.db.flush()
        self._reindex(score_id)
        self.db.commit()

    def delete_all(self, competency_score_id: UUID) -> int:
        deleted = (
            self.db.query(CompetencyObservation)
            .filter(CompetencyObservation.competency_score_id == competency_score_id)
            .delete(synchronize_session=False)
        )
        self.db.commit()
        return deleted

    def _reindex(self, competency_score_id: UUID) -> None:
        remaining = (
            self.db.query(CompetencyObservation)
            .filter(CompetencyObservation.competency_score_id == competency_score_id)
            .order_by(CompetencyObservation.order_index.asc())
            .all()
        )
        for i, obs in enumerate(remaining):
            obs.order_index = i
