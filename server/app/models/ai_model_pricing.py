import uuid

from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class AIModelPricing(Base):
    """Per-token pricing for each AI model, updated by staff."""

    __tablename__ = 'ai_model_pricing'
    __table_args__ = (
        CheckConstraint(
            'input_price_per_million_tokens >= 0',
            name='ck_ai_model_pricing_input_non_negative',
        ),
        CheckConstraint(
            'output_price_per_million_tokens >= 0',
            name='ck_ai_model_pricing_output_non_negative',
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_name = Column(String(80), nullable=False, unique=True, index=True)
    input_price_per_million_tokens = Column(Numeric(12, 6), nullable=False)
    output_price_per_million_tokens = Column(Numeric(12, 6), nullable=False)
    updated_by_user_id = Column(
        UUID(as_uuid=True), ForeignKey('users.id'), nullable=True
    )
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    updated_by_user = relationship('User')
