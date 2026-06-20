from sqlalchemy.orm import Session

from app.adapters.correction.base import CorrectionProvider
from app.adapters.correction.gemini_adapter import GeminiCorrectionAdapter
from app.core.config import settings
from app.schemas.competency_schema import CompetencyEvaluationRequest
from app.schemas.correction_schema import CorrectionRequest, CorrectionResult
from app.services.competency_service import CompetencyService
from app.services.model_config_service import ModelConfigService


class CorrectionService:
    """Orchestrates general correction + cascade of 5 competency agents."""

    def __init__(
        self,
        provider: CorrectionProvider | None = None,
        competency_service: CompetencyService | None = None,
        db: Session | None = None,
    ):
        self.db = db
        selected_model_name = self._resolve_model_name()
        self.provider = provider or GeminiCorrectionAdapter(
            model_name=selected_model_name
        )
        self.competency_service = competency_service or CompetencyService(
            db=db,
            model_name=selected_model_name,
        )

    def _resolve_model_name(self) -> str:
        if not self.db:
            return settings.gemini_model
        return ModelConfigService(self.db).get_runtime_model_name()

    def correct_essay(self, payload: CorrectionRequest) -> CorrectionResult:
        """Run general correction via provider, then cascade all 5 competency agents."""
        correction_result = self.provider.correct_text(payload)

        competency_payload = CompetencyEvaluationRequest(
            essay_text=payload.essay_text,
            theme=payload.theme,
        )
        competency_results = self.competency_service.evaluate_all(competency_payload)

        mapped_results = [
            {
                'competency_code': r.competency_code,
                'title': r.title,
                'score': r.score,
                'status': r.status,
                'notes': r.justification,
            }
            for r in competency_results
        ]

        judge_result = self.competency_service.last_judge_result
        return correction_result.model_copy(
            update={
                'competency_results': mapped_results,
                'judge_result': judge_result.model_dump() if judge_result else None,
            }
        )
