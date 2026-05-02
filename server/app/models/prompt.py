import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base
from app.models.enums import CompetencyCode


class Prompt(Base):
    """
    Model to store and version AI instructions for each competency

    Fields:
    - id: UUID primary key, auto-generated
    - competency_code: Enum field to link prompt to a specific ENEM competency
    - title: Short title for the prompt
    - content: Detailed instructions for the AI to generate the response
    - version: Integer to track prompt versions for updates and improvements
    - is_active: Boolean to indicate if the prompt is currently active for use
    - created_at: Timestamp for when the prompt was created
    """

    __tablename__ = 'prompts'
    __table_args__ = (
        UniqueConstraint(
            'competency_code', 'version', name='uq_prompts_competency_version'
        ),
        Index(
            'uq_prompts_active_by_competency',
            'competency_code',
            unique=True,
            postgresql_where=text('is_active = true'),
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    competency_code = Column(Enum(CompetencyCode), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    content = Column(Text, nullable=False)
    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    author = relationship('User', back_populates='prompt_versions')
