from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

AIModelName = Literal[
    'gemini-1.5-pro', 'gemini-1.5-flash', 'gemini-2.5-flash', 'gpt-4o-mini', 'gpt-4o'
]


class AIModelSettingResponse(BaseModel):
    """Current global AI model setting used by correction prompts."""

    model_name: AIModelName
    updated_by_user_id: UUID | None = None
    updated_by_user_name: str | None = None
    updated_at: datetime | None = None


class AIModelSettingUpdateRequest(BaseModel):
    """Request body to update current global AI model."""

    model_name: AIModelName
