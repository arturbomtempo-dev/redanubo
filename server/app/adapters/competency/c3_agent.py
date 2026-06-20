import json

import httpx

from app.adapters.competency.base import extract_token_usage
from app.core.config import settings
from app.exceptions.base import DomainValidationError
from app.rag.formatting import format_competency_grounding
from app.schemas.competency_schema import (
    CompetencyEvaluationRequest,
    CompetencyEvaluationResult,
)


class C3Agent:
    """Agent responsible for evaluating Competency 3: argumentation quality."""

    competency_code = 'C3'
    competency_title = 'Seleção e organização de argumentos'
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

    def _extract_text_output(self, response_json: dict) -> str:
        candidates = response_json.get('candidates', [])
        if not candidates:
            raise DomainValidationError(
                detail='C3 agent: provider returned empty response',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        parts = candidates[0].get('content', {}).get('parts', [])
        if not parts:
            raise DomainValidationError(
                detail='C3 agent: provider returned invalid response format',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        text_output = parts[0].get('text', '')
        if not text_output:
            raise DomainValidationError(
                detail='C3 agent: provider returned no text output',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        return text_output

    def _sanitize_result(
        self, result: CompetencyEvaluationResult
    ) -> CompetencyEvaluationResult:
        justification = result.justification
        if justification and len(justification) > self.max_justification_length:
            sanitized_justification = (
                justification[: self.max_justification_length - 3].rstrip() + '...'
            )
            return result.model_copy(update={'justification': sanitized_justification})
        return result

    def _sanitize_justification(self, value: object) -> str:
        justification = str(value or '')
        if len(justification) <= self.max_justification_length:
            return justification
        return justification[: self.max_justification_length - 3].rstrip() + '...'

    def _normalize_score(self, score_raw: object) -> int | None:
        if score_raw is None:
            return None

        try:
            score_value = int(float(str(score_raw).strip()))
        except (TypeError, ValueError):
            return None

        if score_value < 0 or score_value > 200:
            return None

        return score_value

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
        details_raw = data.get('details', [])
        details = [str(d) for d in details_raw if isinstance(d, str)]

        result = CompetencyEvaluationResult(
            competency_code=self.competency_code,
            title=self.competency_title,
            score=score,
            status='evaluated',
            justification=justification,
            details=details,
            provider=self.provider_name,
            model=selected_model,
        )
        return self._sanitize_result(result)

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
                    'Módulo de avaliação da competência 3 ainda não implementado.'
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
                detail='C3 agent timeout. Try again in a few seconds.',
                status_code=504,
                error_type='provider_timeout_error',
                title='Competency provider unavailable',
            ) from exc
        except httpx.ConnectError as exc:
            raise DomainValidationError(
                detail='Unable to reach C3 agent provider',
                status_code=503,
                error_type='provider_connection_error',
                title='Competency provider unavailable',
            ) from exc
        except httpx.HTTPStatusError as exc:
            provider_status = exc.response.status_code
            if provider_status == 429:
                raise DomainValidationError(
                    detail='C3 agent provider rate limit exceeded (HTTP 429).',
                    status_code=429,
                    error_type='provider_rate_limit_error',
                    title='Competency provider rate limited',
                ) from exc
            raise DomainValidationError(
                detail=f'C3 agent provider returned HTTP {provider_status}',
                status_code=502,
                error_type='provider_http_error',
                title='Competency provider error',
            ) from exc

        response_json = response.json()
        raw_text = self._extract_text_output(response_json)
        result = self._parse_response(raw_text, selected_model)
        result = self._sanitize_result(result)
        input_tokens, output_tokens = extract_token_usage(response_json)
        return result.model_copy(
            update={'input_tokens': input_tokens, 'output_tokens': output_tokens}
        )
