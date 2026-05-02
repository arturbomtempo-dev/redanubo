from pydantic import BaseModel, ConfigDict, Field


class TranscriptionResult(BaseModel):
    """Result of a transcription operation."""

    model_config = ConfigDict(extra='forbid')

    transcribed_text: str = Field(
        ...,
        description=(
            'Full transcribed and AI-refined text, '
            'with paragraphs and spacing preserved.'
        ),
    )
    status: str = Field(
        ...,
        max_length=40,
        description=(
            'Pipeline status: "success" when Gemini refinement was applied, '
            '"ocr_only" when only OCR was performed (Gemini unavailable or failed).'
        ),
    )
    provider: str = Field(
        ...,
        max_length=40,
        description='OCR provider used for transcription.',
    )
