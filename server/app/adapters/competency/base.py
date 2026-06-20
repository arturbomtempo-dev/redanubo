from typing import Protocol

from app.schemas.competency_schema import (
    CompetencyEvaluationRequest,
    CompetencyEvaluationResult,
)


class CompetencyAgent(Protocol):
    """Protocol defining the interface for a competency evaluation agent."""

    competency_code: str
    competency_title: str

    def evaluate(
        self, payload: CompetencyEvaluationRequest
    ) -> CompetencyEvaluationResult:
        """Evaluate a single competency for the given essay text."""
        ...


def extract_token_usage(response_json: dict) -> tuple[int | None, int | None]:
    """Extract input/output token counts from a Gemini generateContent response.

    Gemini returns `usageMetadata.promptTokenCount` and `candidatesTokenCount`
    on every successful call. Returns (None, None) when the field is absent
    (older models, mocked responses, error paths).
    """
    if not isinstance(response_json, dict):
        return None, None
    usage = response_json.get('usageMetadata')
    if not isinstance(usage, dict):
        return None, None

    def _to_int(value: object) -> int | None:
        if value is None:
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    return _to_int(usage.get('promptTokenCount')), _to_int(
        usage.get('candidatesTokenCount')
    )
