import logging
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.orm import Session

from app.adapters.competency.base import CompetencyAgent
from app.adapters.competency.c1_agent import C1Agent
from app.adapters.competency.c2_agent import C2Agent
from app.adapters.competency.c3_agent import C3Agent
from app.adapters.competency.c4_agent import C4Agent
from app.adapters.competency.c5_agent import C5Agent
from app.adapters.competency.c6_judge_agent import C6JudgeAgent
from app.adapters.mock.fallback_data import MOCK_COMPETENCY_RESULTS
from app.core.config import settings
from app.exceptions.base import DomainValidationError, NotFoundError
from app.models.enums import CompetencyCode
from app.repositories.competency_observation_repository import (
    CompetencyObservationRepository,
)
from app.repositories.competency_score_repository import CompetencyScoreRepository
from app.repositories.essay_repository import EssayRepository
from app.repositories.prompt_repository import PromptRepository
from app.repositories.theme_repository import ThemeRepository
from app.schemas.competency_schema import (
    CompetencyEvaluationRequest,
    CompetencyEvaluationResult,
    FullCorrectionResult,
    JudgeEvaluationResult,
)
from app.services.model_config_service import ModelConfigService
from app.services.model_pricing_service import ModelPricingService

if TYPE_CHECKING:
    from app.rag.retriever import Retriever

logger = logging.getLogger(__name__)

COMPETENCY_AGENTS: dict[str, type[CompetencyAgent]] = {
    'C1': C1Agent,
    'C2': C2Agent,
    'C3': C3Agent,
    'C4': C4Agent,
    'C5': C5Agent,
}
CANONICAL_COMPETENCY_ORDER = ['C1', 'C2', 'C3', 'C4', 'C5']
VALID_ENEM_SCORES = [0, 40, 80, 120, 160, 200]


class CompetencyService:
    """Service that orchestrates competency evaluation agents."""

    def __init__(
        self,
        agents: dict[str, CompetencyAgent] | None = None,
        db: Session | None = None,
        model_name: str | None = None,
        judge_agent: C6JudgeAgent | None = None,
        retriever: 'Retriever | None' = None,
    ):
        self.db = db
        self.agents = agents or {}
        self.model_name = model_name or self._resolve_model_name()
        self.judge_agent = judge_agent
        self.retriever = retriever
        self._last_judge_result: JudgeEvaluationResult | None = None

    @property
    def last_judge_result(self) -> JudgeEvaluationResult | None:
        return self._last_judge_result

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

    def _build_judge_agent(self) -> C6JudgeAgent:
        if self.judge_agent is not None:
            return self.judge_agent
        return C6JudgeAgent(model_name=self.model_name)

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
        return [self._build_mock_result(code) for code in CANONICAL_COMPETENCY_ORDER]

    def evaluate_single(
        self, competency_code: str, payload: CompetencyEvaluationRequest
    ) -> CompetencyEvaluationResult:
        """Evaluate a single competency with independent fallback support."""
        agent = self._build_agent(competency_code)

        try:
            result = agent.evaluate(payload)
        except Exception as exc:
            code_upper = competency_code.upper()
            if settings.use_mock_fallback and code_upper in MOCK_COMPETENCY_RESULTS:
                logger.warning(
                    '%s agent failed (%s) - using mock fallback '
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
            score_repo.recalculate_total_score(correction.id)
            result = result.model_copy(update={'competency_score_id': saved_score.id})

        return result

    def _evaluate_without_fallback(
        self, competency_code: str, payload: CompetencyEvaluationRequest
    ) -> CompetencyEvaluationResult:
        """Evaluate a single competency without fallback and without persistence."""
        agent = self._build_agent(competency_code)
        return agent.evaluate(payload)

    def evaluate_single_from_essay(
        self, competency_code: str, essay_id: UUID
    ) -> CompetencyEvaluationResult:
        payload = self._build_payload_from_essay(essay_id)
        return self.evaluate_single(competency_code, payload)

    def _build_nullified_result(
        self, competency_code: str, c2_justification: str | None
    ) -> CompetencyEvaluationResult:
        agent_class = COMPETENCY_AGENTS.get(competency_code)
        title = agent_class.competency_title if agent_class else competency_code

        return CompetencyEvaluationResult(
            competency_code=competency_code,
            title=title,
            score=0,
            status='nullified_by_c2',
            justification=(
                'Competência anulada: a Competência 2 recebeu nota 0, '
                'o que anula toda a redação conforme as regras do ENEM. '
                'Motivo: ' + (c2_justification or 'não informado.')
            ),
            details=[],
            provider=None,
            model=None,
        )

    def _evaluate_all_cascade(
        self, payload: CompetencyEvaluationRequest
    ) -> list[CompetencyEvaluationResult]:
        c2_result = self._evaluate_without_fallback('C2', payload)

        c2_nullifies = (
            c2_result.status == 'evaluated'
            and c2_result.score is not None
            and int(c2_result.score) == 0
        )

        if c2_nullifies:
            remaining_results = {
                code: self._build_nullified_result(code, c2_result.justification)
                for code in ['C1', 'C3', 'C4', 'C5']
            }
        else:
            remaining_results = {
                code: self._evaluate_without_fallback(code, payload)
                for code in ['C1', 'C3', 'C4', 'C5']
            }

        all_results = {'C2': c2_result, **remaining_results}
        return [all_results[code] for code in CANONICAL_COMPETENCY_ORDER]

    def _snap_to_valid_score(self, value: int) -> int:
        return min(VALID_ENEM_SCORES, key=lambda item: abs(item - value))

    def _run_judge_if_eligible(
        self,
        payload: CompetencyEvaluationRequest,
        results: list[CompetencyEvaluationResult],
    ) -> tuple[list[CompetencyEvaluationResult], JudgeEvaluationResult]:
        if not settings.enable_judge_agent:
            return results, JudgeEvaluationResult(
                status='judge_disabled',
                adjusted=False,
                rationale='Judge agent disabled by configuration.',
                provider=None,
                model=None,
            )

        c2_score = next(
            (
                int(result.score)
                for result in results
                if result.competency_code == 'C2' and result.score is not None
            ),
            None,
        )
        if c2_score == 0:
            return results, JudgeEvaluationResult(
                status='skipped_c2_nullified',
                adjusted=False,
                rationale='Judge skipped because essay was nullified by C2.',
                provider=None,
                model=None,
            )

        if any(
            result.status != 'evaluated' or result.score is None for result in results
        ):
            return results, JudgeEvaluationResult(
                status='skipped_incomplete_results',
                adjusted=False,
                rationale='Judge skipped because not all competencies were evaluated.',
                provider=None,
                model=None,
            )

        judge_result = self._build_judge_agent().evaluate(payload, results)
        if judge_result.status != 'evaluated' or not judge_result.suggested_scores:
            return results, judge_result

        max_delta = max(int(settings.judge_max_score_delta), 0)
        adjusted_results: list[CompetencyEvaluationResult] = []
        changed = False

        for result in results:
            suggested = judge_result.suggested_scores.get(result.competency_code)
            if suggested is None or result.score is None:
                adjusted_results.append(result)
                continue

            current = int(result.score)
            target = int(suggested)
            delta = target - current

            if max_delta == 0:
                applied = current
            elif abs(delta) <= max_delta:
                applied = target
            else:
                applied = current + (max_delta if delta > 0 else -max_delta)
                applied = self._snap_to_valid_score(applied)

            if applied != current:
                changed = True
                details = list(result.details)
                details.append(
                    f'LLM-as-a-Judge adjusted score from {current} to {applied}.'
                )
                adjusted_results.append(
                    result.model_copy(update={'score': applied, 'details': details})
                )
            else:
                adjusted_results.append(result)

        return adjusted_results, judge_result.model_copy(update={'adjusted': changed})

    def _persist_results(
        self,
        results: list[CompetencyEvaluationResult],
        payload: CompetencyEvaluationRequest,
    ) -> list[CompetencyEvaluationResult]:
        if not self.db or not payload.essay_id:
            return results

        score_repo = CompetencyScoreRepository(self.db)
        obs_repo = CompetencyObservationRepository(self.db)
        correction = score_repo.get_or_create_correction(payload.essay_id)
        persisted_results: list[CompetencyEvaluationResult] = []

        for result in results:
            if result.score is None:
                persisted_results.append(result)
                continue

            saved_score = score_repo.create_competency_score(
                correction_id=correction.id,
                competency_code=result.competency_code,
                score=int(result.score),
                comment=result.justification,
            )
            if result.details:
                obs_repo.create_observations(saved_score.id, result.details)
            persisted_results.append(
                result.model_copy(update={'competency_score_id': saved_score.id})
            )

        score_repo.recalculate_total_score(correction.id)
        return persisted_results

    def _record_usage_for_results(
        self,
        results: list[CompetencyEvaluationResult],
        payload: CompetencyEvaluationRequest,
    ) -> None:
        """Persist token usage for each agent run. Best-effort; never raises."""
        if not self.db or not self.model_name:
            return
        try:
            pricing_service = ModelPricingService(self.db)
        except Exception as exc:  # noqa: BLE001 - telemetry only
            logger.warning('Skipping token usage telemetry: %s', exc)
            return

        for result in results:
            if result.input_tokens is None and result.output_tokens is None:
                continue
            pricing_service.record_token_usage(
                model_name=result.model or self.model_name,
                competency_code=result.competency_code,
                input_tokens=result.input_tokens,
                output_tokens=result.output_tokens,
                essay_id=payload.essay_id,
            )

    def _attach_rag_references(
        self, payload: CompetencyEvaluationRequest
    ) -> CompetencyEvaluationRequest:
        """Retrieve same-theme human references and attach them to the payload.

        Best-effort: any failure (or RAG disabled) leaves the payload unchanged,
        so grading proceeds exactly as without RAG.
        """
        if not settings.rag_enabled or self.retriever is None:
            return payload
        try:
            exclude_ids = [str(payload.essay_id)] if payload.essay_id else None
            references = self.retriever.retrieve(
                payload.essay_text, payload.theme, exclude_ids=exclude_ids
            )
        except Exception as exc:  # noqa: BLE001 - degrade gracefully
            logger.warning('RAG retrieval failed, grading without it: %s', exc)
            return payload
        if not references:
            return payload
        logger.info(
            'RAG: injected %d reference(s) for theme "%s".',
            len(references),
            payload.theme,
        )
        return payload.with_rag_references(references)

    def evaluate_all(
        self, payload: CompetencyEvaluationRequest
    ) -> list[CompetencyEvaluationResult]:
        """Evaluate full C2-priority cascade and apply C6 judge before persistence."""
        self._last_judge_result = None
        logger.info(
            'Correction starting essay_id=%s model=%s',
            payload.essay_id,
            self.model_name,
        )
        payload = self._attach_rag_references(payload)
        try:
            results = self._evaluate_all_cascade(payload)
            results, judge_result = self._run_judge_if_eligible(payload, results)
            results = self._persist_results(results, payload)
            self._record_usage_for_results(results, payload)
            self._last_judge_result = judge_result
            return results
        except Exception as exc:
            if not settings.use_mock_fallback:
                raise
            logger.warning(
                'Cascade evaluation failed (%s) - falling back to '
                'mock data for ALL competencies (USE_MOCK_FALLBACK=true).',
                exc,
            )
            mock_results = self._build_all_mock_results()
            mock_results, judge_result = self._run_judge_if_eligible(
                payload, mock_results
            )
            mock_results = self._persist_results(mock_results, payload)
            self._last_judge_result = judge_result
            return mock_results

    def full_correction(
        self, payload: CompetencyEvaluationRequest
    ) -> FullCorrectionResult:
        competency_results = self.evaluate_all(payload)

        scores = [r.score for r in competency_results if r.score is not None]
        overall_score = sum(scores) if scores else None

        c2_nullified = any(r.status == 'nullified_by_c2' for r in competency_results)
        judge_adjusted = bool(
            self._last_judge_result and self._last_judge_result.adjusted
        )

        if c2_nullified:
            summary = (
                'Redação anulada: fuga ao tema ou tipo textual inadequado '
                'identificado pela Competência 2. Nota final: 0.'
            )
        elif judge_adjusted:
            summary = (
                'Correção completa por agentes de competência com calibração '
                'final LLM-as-a-Judge.'
            )
        else:
            summary = (
                'Correção completa por agentes de competência com etapa final '
                'de auditoria LLM-as-a-Judge.'
            )

        return FullCorrectionResult(
            provider='multi_agent',
            model='cascade_v2_with_judge',
            summary=summary,
            overall_score=overall_score,
            competency_results=competency_results,
            judge_result=self._last_judge_result,
        )
