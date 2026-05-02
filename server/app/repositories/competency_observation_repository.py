from uuid import UUID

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
