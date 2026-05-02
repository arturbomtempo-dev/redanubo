import uuid

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.db.base import Base


class EssayCorrection(Base):
    __tablename__ = 'essay_corrections'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    essay_id = Column(
        UUID(as_uuid=True), ForeignKey('essays.id'), unique=True, nullable=False
    )
    total_score = Column(Integer, nullable=True)
    feedback = Column(Text, nullable=True)
    corrected_at = Column(DateTime(timezone=True), server_default=func.now())
