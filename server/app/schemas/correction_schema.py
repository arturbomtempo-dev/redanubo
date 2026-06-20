from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator

from app.schemas.competency_schema import JudgeEvaluationResult


class FeedbackItem(BaseModel):
    model_config = ConfigDict(extra='forbid')

    criterion: str = Field(..., min_length=2, max_length=120)
    comment: str = Field(..., min_length=2, max_length=1200)
    suggestion: str | None = Field(default=None, max_length=1200)
    score: float | None = Field(default=None, ge=0, le=100)


class CompetencyResult(BaseModel):
    model_config = ConfigDict(extra='forbid')

    competency_code: str = Field(..., min_length=2, max_length=40)
    title: str = Field(..., min_length=2, max_length=120)
    score: float | None = Field(default=None, ge=0, le=200)
    status: str = Field(default='not_implemented', min_length=2, max_length=40)
    notes: str | None = Field(default=None, max_length=1200)


class CorrectionRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

    essay_text: str = Field(
        ...,
        min_length=80,
        max_length=8000,
        validation_alias=AliasChoices('essay_text', 'text'),
        description=(
            'Essay text content. Accepts `essay_text` or `text` in request body.'
        ),
    )
    theme: str | None = Field(default=None, max_length=300)

    @field_validator('essay_text')
    @classmethod
    def validate_essay_text(cls, value: str) -> str:
        clean_text = ' '.join(value.split())
        if len(clean_text) < 80:
            raise ValueError('Essay text must contain at least 80 characters')
        if len(clean_text.split(' ')) < 15:
            raise ValueError('Essay text must contain at least 15 words')
        return clean_text


class CorrectionResult(BaseModel):
    model_config = ConfigDict(extra='forbid')

    provider: str
    model: str
    summary: str
    overall_score: float | None = Field(default=None, ge=0, le=100)
    feedback_items: list[FeedbackItem] = Field(default_factory=list)
    competency_results: list[CompetencyResult] = Field(default_factory=list)
    judge_result: JudgeEvaluationResult | None = None
    raw_response: str | None = None
