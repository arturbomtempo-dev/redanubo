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
