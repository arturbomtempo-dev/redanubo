import uuid

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class CompetencyScore(Base):
    __tablename__ = 'competency_scores'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    correction_id = Column(
        UUID(as_uuid=True), ForeignKey('essay_corrections.id'), nullable=False
    )
    competency_code = Column(String(2), nullable=False)
    score = Column(Integer, nullable=True)
    comment = Column(Text, nullable=True)
