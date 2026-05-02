import uuid

from sqlalchemy import Column, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.db.base import Base
from app.models.enums import EssayStatus


class Essay(Base):
    __tablename__ = 'essays'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    theme_id = Column(UUID(as_uuid=True), ForeignKey('themes.id'), nullable=True)
    photo_url = Column(String(500), nullable=True)
    transcription = Column(Text, nullable=True)
    status = Column(Enum(EssayStatus), nullable=False, default=EssayStatus.SUBMITTED)
    submitted_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    results_released_at = Column(DateTime(timezone=True), nullable=True)
    email_notified_at = Column(DateTime(timezone=True), nullable=True)
