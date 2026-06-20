import json
import logging

import httpx

from app.adapters.competency.base import extract_token_usage
from app.core.config import settings
from app.exceptions.base import DomainValidationError
from app.rag.formatting import format_competency_grounding
from app.schemas.competency_schema import (
    CompetencyEvaluationRequest,
    CompetencyEvaluationResult,
)

logger = logging.getLogger(__name__)

_VALID_SCORES = frozenset({0, 40, 80, 120, 160, 200})


class C2Agent:
    """Agent responsible for evaluating Competency 2: Compreensão da proposta.

    Evaluates three core aspects:
    1. Theme approach — whether the student addresses the proposed theme with
       all relevant keywords and avoids tangential or off-topic writing.
    2. Text type — whether the essay follows the dissertative-argumentative
       genre expected in the ENEM (introduction, development, conclusion).
    3. Sociocultural repertoire — whether the student uses pertinent,
       legitimised references (data, citations, historical facts) to
       support the thesis and arguments.

    Critical rule: a score of 0 in C2 (off-topic / tangential theme / wrong
    text type / blank essay) nullifies the entire essay — all other
    competencies receive 0 automatically.

    Safety mechanism: when the primary evaluation returns score 0, a second
    confirmation call verifies the nullification decision to prevent
    false positives. This mirrors the ENEM practice where a second
    evaluator reviews zero-score decisions.
    """

    competency_code = 'C2'
    competency_title = 'Compreensão da proposta'
    provider_name = 'gemini'
    api_version = 'v1beta'
    max_justification_length = 2000

    def __init__(
        self,
        prompt_content: str | None = None,
        model_name: str | None = None,
    ) -> None:
        self.prompt_content = prompt_content
        self.model = model_name or settings.gemini_model
        self.timeout_seconds = settings.gemini_timeout_seconds
        self.api_key = settings.gemini_api_key

    def _normalize_model_name(self, model_name: str) -> str:
        return model_name.removeprefix('models/').strip()

    def _build_endpoint(self, model_name: str) -> str:
        normalized = self._normalize_model_name(model_name)
        return (
            'https://generativelanguage.googleapis.com/'
            f'{self.api_version}/models/{normalized}'
            f':generateContent?key={self.api_key}'
        )

    def _build_prompt(self, payload: CompetencyEvaluationRequest) -> str:
        parts = [self.prompt_content]

        if payload.theme:
            parts.append(f'\nTema da redação: {payload.theme}')

        if payload.motivational_texts:
            parts.append('\nTextos motivadores:')
            for index, text in enumerate(payload.motivational_texts, start=1):
                parts.append(f'\nTexto {index}:\n{text}')

        grounding = format_competency_grounding(
            payload.rag_references,
            self.competency_code,
            char_limit=settings.rag_justification_char_limit,
        )
        if grounding:
            parts.append(grounding)

        parts.append(f'\nRedação do aluno:\n{payload.essay_text}')
        return '\n'.join(parts)

    def _build_zero_confirmation_prompt(
        self,
        payload: CompetencyEvaluationRequest,
        initial_result: CompetencyEvaluationResult,
    ) -> str:
        """Build a second-pass prompt to confirm a zero-score decision.

        When the first evaluation returns score 0, this prompt asks the model
        to act as a second evaluator and verify the nullification. This
        prevents false positives that would incorrectly nullify the entire essay.
        """
        return (
            'Você é um segundo corretor do ENEM, atuando como revisor de '
            'segurança para decisões de ANULAÇÃO na Competência 2.\n\n'
            'Um primeiro corretor avaliou a redação abaixo e atribuiu '
            'score 0 (anulação total). Sua tarefa é CONFIRMAR ou REVERTER '
            'essa decisão, analisando com rigor se realmente se trata de:\n'
            '- Fuga total ao tema (o texto não aborda o tema proposto)\n'
            '- Tipo textual inadequado (não é dissertativo-argumentativo)\n'
            '- Cópia integral dos textos motivadores\n'
            '- Texto em branco ou insuficiente\n\n'
            'ATENÇÃO: anulação é uma decisão GRAVE que zera toda a redação. '
            'Só confirme se houver evidência clara e inequívoca. Se o texto '
            'abordar o tema mesmo que de forma tangencial ou superficial, '
            'NÃO confirme a anulação — atribua a nota adequada (40 ou 80).\n\n'
            f'Tema da redação: {payload.theme or "não informado"}\n\n'
            f'Justificativa do primeiro corretor para a anulação:\n'
            f'{initial_result.justification or "não informada"}\n\n'
            f'Redação do aluno:\n{payload.essay_text}\n\n'
            'Responda APENAS JSON válido:\n'
            '{\n'
            '  "confirmed_zero": true ou false,\n'
            '  "recommended_score": <0, 40, 80, 120, 160 ou 200>,\n'
            '  "justification": "<sua justificativa como segundo corretor>",\n'
            '  "details": ["<observação 1>", "<observação 2>"]\n'
            '}'
        )

    def _extract_text_output(self, response_json: dict) -> str:
        candidates = response_json.get('candidates', [])
        if not candidates:
            raise DomainValidationError(
                detail='C2 agent: provider returned empty response',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        parts = candidates[0].get('content', {}).get('parts', [])
        if not parts:
            raise DomainValidationError(
                detail='C2 agent: provider returned invalid response format',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        text_output = parts[0].get('text', '')
        if not text_output:
            raise DomainValidationError(
                detail='C2 agent: provider returned no text output',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        return text_output

    def _normalize_score(self, score_raw: object) -> int | None:
        if score_raw is None:
            return None
        try:
            value = int(float(str(score_raw).strip()))
        except (TypeError, ValueError):
            return None
        return value if value in _VALID_SCORES else None

    def _sanitize_justification(self, value: object) -> str:
        justification = str(value or '')
        if len(justification) <= self.max_justification_length:
            return justification
        return justification[: self.max_justification_length - 3].rstrip() + '...'

    def _parse_response(
        self, raw_text: str, selected_model: str
    ) -> CompetencyEvaluationResult:
        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError:
            return CompetencyEvaluationResult(
                competency_code=self.competency_code,
                title=self.competency_title,
                score=None,
                status='parse_error',
                justification=raw_text.strip()
                or 'Resposta não estruturada do provedor.',
                details=[],
                provider=self.provider_name,
                model=selected_model,
            )

        score = self._normalize_score(data.get('score'))
        justification = self._sanitize_justification(data.get('justification', ''))
        details = [str(d) for d in data.get('details', []) if isinstance(d, str)]
        status = 'evaluated' if score is not None else 'parse_error'

        return CompetencyEvaluationResult(
            competency_code=self.competency_code,
            title=self.competency_title,
            score=score,
            status=status,
            justification=justification,
            details=details,
            provider=self.provider_name,
            model=selected_model,
        )

    def _confirm_zero_score(
        self,
        payload: CompetencyEvaluationRequest,
        initial_result: CompetencyEvaluationResult,
        selected_model: str,
    ) -> CompetencyEvaluationResult:
        """Run a second evaluation to confirm a zero-score (nullification) decision.

        If the confirmation disagrees with the zero, returns the corrected result.
        If the confirmation call fails for any reason, the initial zero stands
        (fail-safe: avoids silently ignoring a legitimate nullification).
        """
        confirmation_payload = {
            'contents': [
                {
                    'parts': [
                        {
                            'text': self._build_zero_confirmation_prompt(
                                payload, initial_result
                            ),
                        }
                    ]
                }
            ],
            'generationConfig': {
                'responseMimeType': 'application/json',
                'temperature': 0.0,
                'topP': 0.1,
            },
        }

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(
                    self._build_endpoint(selected_model),
                    json=confirmation_payload,
                )
                response.raise_for_status()
        except (httpx.TimeoutException, httpx.ConnectError, httpx.HTTPStatusError):
            logger.warning(
                'C2 zero-score confirmation call failed; keeping initial zero.'
            )
            return initial_result

        try:
            raw_text = self._extract_text_output(response.json())
            data = json.loads(raw_text)
        except (DomainValidationError, json.JSONDecodeError, TypeError):
            logger.warning(
                'C2 zero-score confirmation response unparseable; keeping initial zero.'
            )
            return initial_result

        confirmed_zero = data.get('confirmed_zero', True)
        if confirmed_zero:
            return initial_result

        recommended_score = self._normalize_score(data.get('recommended_score'))
        if recommended_score is None or recommended_score == 0:
            return initial_result

        justification = self._sanitize_justification(
            data.get('justification', initial_result.justification)
        )
        details = [str(d) for d in data.get('details', []) if isinstance(d, str)]

        logger.info(
            'C2 zero-score REVERSED by confirmation pass: %d -> %d',
            0,
            recommended_score,
        )

        return CompetencyEvaluationResult(
            competency_code=self.competency_code,
            title=self.competency_title,
            score=recommended_score,
            status='evaluated',
            justification=justification,
            details=details or initial_result.details,
            provider=self.provider_name,
            model=selected_model,
        )

    def evaluate(
        self, payload: CompetencyEvaluationRequest
    ) -> CompetencyEvaluationResult:
        if not self.prompt_content:
            return CompetencyEvaluationResult(
                competency_code=self.competency_code,
                title=self.competency_title,
                score=None,
                status='pending_module',
                justification=(
                    'Módulo de avaliação da competência 2 ainda não implementado.'
                ),
                details=[],
                provider=None,
                model=None,
            )

        if not self.api_key:
            raise DomainValidationError(
                detail='Gemini API is not configured',
                status_code=503,
                error_type='service_unavailable',
                title='Service unavailable',
            )

        selected_model = self._normalize_model_name(self.model)
        request_payload = {
            'contents': [{'parts': [{'text': self._build_prompt(payload)}]}],
            'generationConfig': {
                'responseMimeType': 'application/json',
                'temperature': 0.1,
                'topP': 0.2,
            },
        }

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(
                    self._build_endpoint(selected_model),
                    json=request_payload,
                )
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise DomainValidationError(
                detail='C2 agent timeout. Try again in a few seconds.',
                status_code=504,
                error_type='provider_timeout_error',
                title='Competency provider unavailable',
            ) from exc
        except httpx.ConnectError as exc:
            raise DomainValidationError(
                detail='Unable to reach C2 agent provider',
                status_code=503,
                error_type='provider_connection_error',
                title='Competency provider unavailable',
            ) from exc
        except httpx.HTTPStatusError as exc:
            provider_status = exc.response.status_code
            logger.error(
                'C2 agent Gemini error (HTTP %s): %s',
                provider_status,
                exc.response.text,
            )
            if provider_status == 429:
                raise DomainValidationError(
                    detail='C2 agent provider rate limit exceeded (HTTP 429).',
                    status_code=429,
                    error_type='provider_rate_limit_error',
                    title='Competency provider rate limited',
                ) from exc
            raise DomainValidationError(
                detail=f'C2 agent provider returned HTTP {provider_status}',
                status_code=502,
                error_type='provider_http_error',
                title='Competency provider error',
            ) from exc

        response_json = response.json()
        raw_text = self._extract_text_output(response_json)
        result = self._parse_response(raw_text, selected_model)
        input_tokens, output_tokens = extract_token_usage(response_json)
        result = result.model_copy(
            update={'input_tokens': input_tokens, 'output_tokens': output_tokens}
        )

        if (
            result.status == 'evaluated'
            and result.score is not None
            and int(result.score) == 0
        ):
            result = self._confirm_zero_score(payload, result, selected_model)

        return result
