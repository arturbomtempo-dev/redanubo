import logging
from uuid import UUID

from sqlalchemy.orm import Session

from app.adapters.competency.base import CompetencyAgent
from app.adapters.competency.c1_agent import C1Agent
from app.adapters.competency.c2_agent import C2Agent
from app.adapters.competency.c3_agent import C3Agent
from app.adapters.competency.c4_agent import C4Agent
from app.adapters.competency.c5_agent import C5Agent
from app.adapters.mock.fallback_data import MOCK_COMPETENCY_RESULTS
from app.core.config import settings
from app.exceptions.base import DomainValidationError, NotFoundError
from app.models.enums import CompetencyCode
from app.repositories.competency_observation_repository import CompetencyObservationRepository
from app.repositories.competency_score_repository import CompetencyScoreRepository
from app.repositories.essay_repository import EssayRepository
from app.repositories.prompt_repository import PromptRepository
from app.repositories.theme_repository import ThemeRepository
from app.schemas.competency_schema import (
    CompetencyEvaluationRequest,
    CompetencyEvaluationResult,
    FullCorrectionResult,
)
from app.services.model_config_service import ModelConfigService

logger = logging.getLogger(__name__)

COMPETENCY_AGENTS: dict[str, type[CompetencyAgent]] = {
    'C1': C1Agent,
    'C2': C2Agent,
    'C3': C3Agent,
    'C4': C4Agent,
    'C5': C5Agent,
}


class CompetencyService:
    """Service that orchestrates competency evaluation agents."""

    def __init__(
        self,
        agents: dict[str, CompetencyAgent] | None = None,
        db: Session | None = None,
        model_name: str | None = None,
    ):
        self.db = db
        self.agents = agents or {}
        self.model_name = model_name or self._resolve_model_name()

    def _resolve_model_name(self) -> str | None:
        if not self.db:
            return None
        return ModelConfigService(self.db).get_runtime_model_name()

    def _build_agent(self, competency_code: str) -> CompetencyAgent:
        code_upper = competency_code.upper()

        if code_upper in self.agents:
            return self.agents[code_upper]

        agent_class = COMPETENCY_AGENTS.get(code_upper)
        if not agent_class:
            valid_codes = ', '.join(sorted(COMPETENCY_AGENTS.keys()))
            raise ValueError(
                f'Unknown competency code: {competency_code}. '
                f'Valid codes: {valid_codes}'
            )

        if self.db:
            code_enum = CompetencyCode(code_upper)
            prompt = PromptRepository(self.db).get_active_by_competency_code(code_enum)
            prompt_content = prompt.content if prompt else None
            return agent_class(
                prompt_content=prompt_content,
                model_name=self.model_name,
            )

        return agent_class(model_name=self.model_name)

    def _build_payload_from_essay(self, essay_id: UUID) -> CompetencyEvaluationRequest:
        if not self.db:
            raise ValueError('Database session is required to build payload from essay')

        essay = EssayRepository(self.db).get_by_id(essay_id)
        if not essay:
            raise NotFoundError(f'Essay {essay_id} not found')

        if not essay.transcription or not essay.transcription.strip():
            raise DomainValidationError(
                detail='Essay transcription is empty and cannot be evaluated.',
                status_code=422,
                error_type='invalid_essay_error',
                title='Invalid essay data',
            )

        theme_title: str | None = None
        motivational_texts: list[str] = []

        if essay.theme_id:
            theme_repository = ThemeRepository(self.db)
            theme = theme_repository.get_by_id(essay.theme_id)
            if theme:
                theme_title = theme.title
                theme_motivational_texts = (
                    theme_repository.get_motivational_texts_by_theme_id(essay.theme_id)
                )
                motivational_texts = [
                    f'{text.title}\n{text.content}' if text.title else text.content
                    for text in theme_motivational_texts
                    if text.content
                ]

        return CompetencyEvaluationRequest(
            essay_text=essay.transcription,
            theme=theme_title,
            motivational_texts=motivational_texts,
            essay_id=essay.id,
        )

    def _build_mock_result(self, competency_code: str) -> CompetencyEvaluationResult:
        """Build a mock result from fallback data for a given competency."""
        code_upper = competency_code.upper()
        mock = MOCK_COMPETENCY_RESULTS[code_upper]
        agent_class = COMPETENCY_AGENTS.get(code_upper)
        title = agent_class.competency_title if agent_class else code_upper

        return CompetencyEvaluationResult(
            competency_code=code_upper,
            title=title,
            score=mock['score'],
            status='evaluated',
            justification=mock['justification'],
            details=mock['details'],
            provider='mock_fallback',
            model=None,
        )

    def _build_all_mock_results(self) -> list[CompetencyEvaluationResult]:
        """Build mock results for ALL competencies (all-or-nothing fallback)."""
        canonical_order = ['C1', 'C2', 'C3', 'C4', 'C5']
        return [self._build_mock_result(code) for code in canonical_order]

    def evaluate_single(
        self, competency_code: str, payload: CompetencyEvaluationRequest
    ) -> CompetencyEvaluationResult:
        """Evaluate a single competency.

        When called individually (not from ``evaluate_all``), falls back to
        mock data on API errors if ``USE_MOCK_FALLBACK`` is enabled.
        """
        agent = self._build_agent(competency_code)

        try:
            result = agent.evaluate(payload)
        except Exception as exc:
            code_upper = competency_code.upper()
            if settings.use_mock_fallback and code_upper in MOCK_COMPETENCY_RESULTS:
                logger.warning(
                    '%s agent failed (%s) — using mock fallback '
                    '(USE_MOCK_FALLBACK=true).',
                    code_upper,
                    exc,
                )
                result = self._build_mock_result(code_upper)
            else:
                raise

        if self.db and payload.essay_id and result.status == 'evaluated':
            score_repo = CompetencyScoreRepository(self.db)
            obs_repo = CompetencyObservationRepository(self.db)
            correction = score_repo.get_or_create_correction(payload.essay_id)
            saved_score = score_repo.create_competency_score(
                correction_id=correction.id,
                competency_code=competency_code.upper(),
                score=int(result.score) if result.score is not None else None,
                comment=result.justification,
            )
            if result.details:
                obs_repo.create_observations(saved_score.id, result.details)
            result = result.model_copy(update={'competency_score_id': saved_score.id})

        return result

    def _evaluate_without_fallback(
        self, competency_code: str, payload: CompetencyEvaluationRequest
    ) -> CompetencyEvaluationResult:
        """Evaluate a single competency letting exceptions propagate."""
        agent = self._build_agent(competency_code)
        result = agent.evaluate(payload)

        if self.db and payload.essay_id and result.status == 'evaluated':
            score_repo = CompetencyScoreRepository(self.db)
            obs_repo = CompetencyObservationRepository(self.db)
            correction = score_repo.get_or_create_correction(payload.essay_id)
            saved_score = score_repo.create_competency_score(
                correction_id=correction.id,
                competency_code=competency_code.upper(),
                score=int(result.score) if result.score is not None else None,
                comment=result.justification,
            )
            if result.details:
                obs_repo.create_observations(saved_score.id, result.details)
            result = result.model_copy(update={'competency_score_id': saved_score.id})

        return result

    def evaluate_single_from_essay(
        self, competency_code: str, essay_id: UUID
    ) -> CompetencyEvaluationResult:
        payload = self._build_payload_from_essay(essay_id)
        return self.evaluate_single(competency_code, payload)

    def _build_nullified_result(
        self, competency_code: str, c2_justification: str | None
    ) -> CompetencyEvaluationResult:
        """Build a zero-score result for a competency nullified by C2."""
        agent_class = COMPETENCY_AGENTS.get(competency_code)
        title = agent_class.competency_title if agent_class else competency_code

        return CompetencyEvaluationResult(
            competency_code=competency_code,
            title=title,
            score=0,
            status='nullified_by_c2',
            justification=(
                'Competência anulada: a Competência 2 (Compreensão da proposta) '
                'recebeu nota 0, o que anula toda a redação conforme as regras '
                'do ENEM. Motivo da anulação na C2: '
                + (c2_justification or 'não informado.')
            ),
            details=[],
            provider=None,
            model=None,
        )

    def evaluate_all(
        self, payload: CompetencyEvaluationRequest
    ) -> list[CompetencyEvaluationResult]:
        """Evaluate all competencies in cascade with C2-priority nullification.

        The cascade evaluates C2 first. If C2 scores 0 (off-topic, wrong text
        type, blank essay), the entire essay is nullified: all remaining
        competencies automatically receive score 0.

        Mock fallback is **all-or-nothing**: if any competency agent fails and
        ``USE_MOCK_FALLBACK`` is enabled, ALL competencies use mock data to
        ensure consistency (no partial real/mock mix in a single correction).

        Execution order: C2 (priority) → C1 → C3 → C4 → C5.
        Results are returned in canonical order: C1, C2, C3, C4, C5.
        """
        try:
            return self._evaluate_all_cascade(payload)
        except Exception as exc:
            if not settings.use_mock_fallback:
                raise
            logger.warning(
                'Cascade evaluation failed (%s) — falling back to '
                'mock data for ALL competencies (USE_MOCK_FALLBACK=true).',
                exc,
            )
            results = self._build_all_mock_results()
            self._persist_results(results, payload)
            return results

    def _persist_results(
        self,
        results: list[CompetencyEvaluationResult],
        payload: CompetencyEvaluationRequest,
    ) -> None:
        """Persist a list of competency results to the database."""
        if not self.db or not payload.essay_id:
            return
        score_repo = CompetencyScoreRepository(self.db)
        obs_repo = CompetencyObservationRepository(self.db)
        correction = score_repo.get_or_create_correction(payload.essay_id)
        for result in results:
            if result.status == 'evaluated':
                saved_score = score_repo.create_competency_score(
                    correction_id=correction.id,
                    competency_code=result.competency_code,
                    score=(int(result.score) if result.score is not None else None),
                    comment=result.justification,
                )
                if result.details:
                    obs_repo.create_observations(saved_score.id, result.details)

    def _evaluate_all_cascade(
        self, payload: CompetencyEvaluationRequest
    ) -> list[CompetencyEvaluationResult]:
        """Run the real cascade (no fallback). Exceptions propagate up."""
        c2_result = self._evaluate_without_fallback('C2', payload)

        c2_nullifies = (
            c2_result.status == 'evaluated'
            and c2_result.score is not None
            and int(c2_result.score) == 0
        )

        remaining_codes = ['C1', 'C3', 'C4', 'C5']

        if c2_nullifies:
            remaining_results = {
                code: self._build_nullified_result(code, c2_result.justification)
                for code in remaining_codes
            }
            if self.db and payload.essay_id:
                score_repo = CompetencyScoreRepository(self.db)
                correction = score_repo.get_or_create_correction(payload.essay_id)
                for code in remaining_codes:
                    score_repo.create_competency_score(
                        correction_id=correction.id,
                        competency_code=code,
                        score=0,
                        comment=remaining_results[code].justification,
                    )
        else:
            remaining_results = {
                code: self._evaluate_without_fallback(code, payload)
                for code in remaining_codes
            }

        canonical_order = ['C1', 'C2', 'C3', 'C4', 'C5']
        all_results = {'C2': c2_result, **remaining_results}
        return [all_results[code] for code in canonical_order]

    def full_correction(
        self, payload: CompetencyEvaluationRequest
    ) -> FullCorrectionResult:
        """Run all competency agents in cascade and produce a full correction result."""
        competency_results = self.evaluate_all(payload)

        scores = [r.score for r in competency_results if r.score is not None]
        overall_score = sum(scores) if scores else None

        c2_nullified = any(r.status == 'nullified_by_c2' for r in competency_results)
        summary = (
            'Redação anulada: fuga ao tema ou tipo textual inadequado '
            'identificado pela Competência 2. Nota final: 0.'
            if c2_nullified
            else 'Correção completa por agentes de competência.'
        )

        return FullCorrectionResult(
            provider='multi_agent',
            model='cascade_v1',
            summary=summary,
            overall_score=overall_score,
            competency_results=competency_results,
        )
