from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import EssayStatus


class EssayCreateFromTranscription(BaseModel):
    """
    Schema for creating an essay record from a transcription result.

    Fields:
    - transcription: Full transcribed text, preserving paragraphs and line breaks.
    - user_id: UUID of the student who owns this essay (optional for now).
    - theme_id: UUID of the associated theme (optional).
    - photo_url: URL to the original essay image stored in Cloudinary (optional).
    """

    transcription: str = Field(
        ...,
        min_length=100,
        description=(
            'Full transcribed text from the essay image, with paragraphs preserved.'
        ),
    )
    user_id: UUID | None = Field(
        None, description='UUID of the student who owns this essay.'
    )
    theme_id: UUID | None = Field(
        None, description='UUID of the associated writing theme.'
    )
    photo_url: str | None = Field(None, description='URL to the original essay image.')


class EssayDraftCreate(BaseModel):
    """
    Schema for creating a draft essay when automatic transcription fails.

    The transcription field is optional — the user will type it manually
    on the review page.
    """

    user_id: UUID | None = Field(
        None, description='UUID of the student who owns this essay.'
    )
    theme_id: UUID | None = Field(
        None, description='UUID of the associated writing theme.'
    )
    photo_url: str | None = Field(None, description='URL to the original essay image.')


class EssayTranscriptionUpdate(BaseModel):
    """
    Schema for updating the transcription text of an essay.

    Used when the user reviews the OCR output and makes manual corrections
    before submitting the essay for competency evaluation.
    """

    transcription: str = Field(
        ...,
        description=(
            'Revised transcription text after user review and editing. '
            'Drafts may be saved at any length; the 100-character minimum is '
            'enforced only when submitting for correction.'
        ),
    )


class EssayResponse(BaseModel):
    """
    Schema for the full essay response, returned after create, update, or retrieve.
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID | None
    theme_id: UUID | None
    photo_url: str | None
    transcription: str | None
    status: EssayStatus
    submitted_at: datetime
    results_released_at: datetime | None = None


class StudentEssayResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    theme_id: UUID | None
    theme_title: str | None
    status: EssayStatus
    submitted_at: datetime
    results_released_at: datetime | None = None
