import uuid

from sqlalchemy import Column, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class CompetencyObservation(Base):
    __tablename__ = 'competency_observations'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    competency_score_id = Column(
        UUID(as_uuid=True),
        ForeignKey('competency_scores.id', ondelete='CASCADE'),
        nullable=False,
    )
    content = Column(Text, nullable=False)
    order_index = Column(Integer, nullable=False, default=0)
