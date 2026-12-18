from typing import Protocol

from app.schemas.competency_schema import (
    CompetencyEvaluationRequest,
    CompetencyEvaluationResult,
)


class CompetencyAgent(Protocol):
    competency_code: str
    competency_title: str

    def evaluate(
        self, payload: CompetencyEvaluationRequest
    ) -> CompetencyEvaluationResult: ...


def extract_token_usage(response_json: dict) -> tuple[int | None, int | None]:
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
