from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import CompetencyCode


class PromptCreateRequest(BaseModel):
    """Request body to create a new prompt version."""

    title: str = Field(..., min_length=3, max_length=150)
    content: str = Field(..., min_length=20)


class PromptVersionResponse(BaseModel):
    """Prompt version payload used by list/history endpoints."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    competency_code: CompetencyCode
    title: str
    content: str
    version: int
    is_active: bool
    user_id: UUID | None = None
    author_name: str | None = None
    created_at: datetime | None = None


class PromptHistoryResponse(BaseModel):
    """Paginated history response for one competency."""

    competency_code: CompetencyCode
    items: list[PromptVersionResponse]
    page: int
    page_size: int
    total: int
    has_more: bool


class PromptDeleteResponse(BaseModel):
    """Delete confirmation payload."""

    detail: str
