import uuid

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.db.base import Base
from app.models.enums import MotivationalTextKind


class Theme(Base):
    __tablename__ = 'themes'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(300), nullable=False)
    week_number = Column(Integer, nullable=False)
    release_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
    is_active = Column(
        Boolean, nullable=False, default=True, server_default=text('true')
    )
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    video_url = Column(String(2048), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    results_released_at = Column(DateTime(timezone=True), nullable=True)
    released_by_user_id = Column(
        UUID(as_uuid=True), ForeignKey('users.id'), nullable=True
    )


class ThemeAxis(Base):
    __tablename__ = 'theme_axes'

    theme_id = Column(
        UUID(as_uuid=True), ForeignKey('themes.id'), primary_key=True, nullable=False
    )
    axis_id = Column(
        UUID(as_uuid=True), ForeignKey('axes.id'), primary_key=True, nullable=False
    )


class MotivationalText(Base):
    __tablename__ = 'motivational_texts'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    theme_id = Column(UUID(as_uuid=True), ForeignKey('themes.id'), nullable=False)
    title = Column(String(300), nullable=True)
    content = Column(String(5000), nullable=False)
    kind = Column(
        Enum(MotivationalTextKind),
        nullable=False,
        default=MotivationalTextKind.TEXT,
        server_default=MotivationalTextKind.TEXT.value,
    )
    image_url = Column(String(500), nullable=True)
