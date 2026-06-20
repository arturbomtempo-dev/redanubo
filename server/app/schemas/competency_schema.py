import re
from uuid import UUID

from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    Field,
    PrivateAttr,
    field_validator,
)

from app.rag.interfaces import RetrievedReference


class CompetencyEvaluationRequest(BaseModel):
    """Request payload for evaluating a single competency."""

    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    _rag_references: list[RetrievedReference] = PrivateAttr(default_factory=list)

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
    motivational_texts: list[str] = Field(default_factory=list)
    essay_id: UUID | None = Field(default=None)

    @property
    def rag_references(self) -> list[RetrievedReference]:
        """Internal RAG calibration references; never accepted from API input."""
        return self._rag_references

    def with_rag_references(
        self, references: list[RetrievedReference]
    ) -> 'CompetencyEvaluationRequest':
        payload = self.model_copy()
        payload._rag_references = list(references)
        return payload

    @field_validator('essay_text')
    @classmethod
    def validate_essay_text(cls, value: str) -> str:
        normalized_line_endings = (
            value.replace('\r\n', '\n').replace('\r', '\n').strip()
        )
        normalized_lines = [
            re.sub(r'[ \t]+', ' ', line).strip()
            for line in normalized_line_endings.split('\n')
        ]

        rebuilt_lines: list[str] = []
        previous_blank = False
        for line in normalized_lines:
            if not line:
                if rebuilt_lines and not previous_blank:
                    rebuilt_lines.append('')
                previous_blank = True
                continue
            rebuilt_lines.append(line)
            previous_blank = False

        clean_text = '\n'.join(rebuilt_lines).strip()
        validation_basis = ' '.join(clean_text.split())

        if len(validation_basis) < 80:
            raise ValueError('Essay text must contain at least 80 characters')
        if len(validation_basis.split(' ')) < 15:
            raise ValueError('Essay text must contain at least 15 words')
        return clean_text


class CompetencyEvaluationResult(BaseModel):
    """Result of a single competency evaluation by an AI agent."""

    model_config = ConfigDict(extra='forbid')

    competency_code: str = Field(..., min_length=2, max_length=40)
    title: str = Field(..., min_length=2, max_length=120)
    score: float | None = Field(default=None, ge=0, le=200)
    status: str = Field(default='pending_module', min_length=2, max_length=40)
    justification: str | None = Field(default=None, max_length=2000)
    details: list[str] = Field(default_factory=list)
    provider: str | None = None
    model: str | None = None
    competency_score_id: UUID | None = None
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)


class JudgeEvaluationResult(BaseModel):
    """Result returned by the LLM-as-a-Judge agent (C6)."""

    model_config = ConfigDict(extra='forbid')

    status: str = Field(default='not_executed', min_length=2, max_length=60)
    adjusted: bool = False
    rationale: str | None = Field(default=None, max_length=2000)
    provider: str | None = None
    model: str | None = None
    suggested_scores: dict[str, int] = Field(default_factory=dict)


class FullCorrectionResult(BaseModel):
    """Aggregated result from all five competency agents plus general correction."""

    model_config = ConfigDict(extra='forbid')

    provider: str
    model: str
    summary: str
    overall_score: float | None = Field(default=None, ge=0, le=1000)
    competency_results: list[CompetencyEvaluationResult] = Field(default_factory=list)
    judge_result: JudgeEvaluationResult | None = None
    raw_response: str | None = None
