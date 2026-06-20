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


class C4Agent:
    """Evaluate Competency 4: Coesão e mecanismos linguísticos."""

    competency_code = 'C4'
    competency_title = 'Coesão e mecanismos linguísticos'
    provider_name = 'gemini'
    api_version = 'v1beta'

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

    def _extract_text_output(self, response_json: dict) -> str:
        candidates = response_json.get('candidates', [])
        if not candidates:
            raise DomainValidationError(
                detail='C4 agent: provider returned empty response',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        parts = candidates[0].get('content', {}).get('parts', [])
        if not parts:
            raise DomainValidationError(
                detail='C4 agent: provider returned invalid response format',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        text_output = parts[0].get('text', '')
        if not text_output:
            raise DomainValidationError(
                detail='C4 agent: provider returned no text output',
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
        justification = str(data.get('justification', ''))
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
                    'Módulo de avaliação da competência 4 ainda não implementado.'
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
                detail='C4 agent timeout. Try again in a few seconds.',
                status_code=504,
                error_type='provider_timeout_error',
                title='Competency provider unavailable',
            ) from exc
        except httpx.ConnectError as exc:
            raise DomainValidationError(
                detail='Unable to reach C4 agent provider',
                status_code=503,
                error_type='provider_connection_error',
                title='Competency provider unavailable',
            ) from exc
        except httpx.HTTPStatusError as exc:
            provider_status = exc.response.status_code
            logger.error(
                'C4 agent Gemini error (HTTP %s): %s',
                provider_status,
                exc.response.text,
            )
            if provider_status == 429:
                raise DomainValidationError(
                    detail='C4 agent provider rate limit exceeded (HTTP 429).',
                    status_code=429,
                    error_type='provider_rate_limit_error',
                    title='Competency provider rate limited',
                ) from exc
            raise DomainValidationError(
                detail=f'C4 agent provider returned HTTP {provider_status}',
                status_code=502,
                error_type='provider_http_error',
                title='Competency provider error',
            ) from exc

        response_json = response.json()
        raw_text = self._extract_text_output(response_json)
        result = self._parse_response(raw_text, selected_model)
        input_tokens, output_tokens = extract_token_usage(response_json)
        return result.model_copy(
            update={'input_tokens': input_tokens, 'output_tokens': output_tokens}
        )
