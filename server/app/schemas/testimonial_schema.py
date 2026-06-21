from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TestimonialCreate(BaseModel):
    content: str
    university: str | None = None
    course: str | None = None
    photo_url: str | None = Field(None, max_length=2048)

    @field_validator('content')
    @classmethod
    def validate_content(cls, value: str) -> str:
        stripped = value.strip()
        if len(stripped) < 20:
            raise ValueError('O depoimento deve ter pelo menos 20 caracteres.')
        return stripped

    model_config = ConfigDict(from_attributes=True)


class TestimonialResponse(BaseModel):
    id: UUID
    user_id: UUID
    content: str
    university: str | None
    course: str | None
    photo_url: str | None
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
