import uuid

from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.db.base import Base


class AITokenUsage(Base):
    """Records token usage per Gemini call so the cost-per-essay estimate is real."""

    __tablename__ = 'ai_token_usage'
    __table_args__ = (
        CheckConstraint(
            'input_tokens >= 0', name='ck_ai_token_usage_input_non_negative'
        ),
        CheckConstraint(
            'output_tokens >= 0', name='ck_ai_token_usage_output_non_negative'
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    essay_id = Column(
        UUID(as_uuid=True), ForeignKey('essays.id'), nullable=True, index=True
    )
    competency_code = Column(String(16), nullable=True)
    model_name = Column(String(80), nullable=False, index=True)
    input_tokens = Column(Integer, nullable=False, default=0)
    output_tokens = Column(Integer, nullable=False, default=0)
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )
