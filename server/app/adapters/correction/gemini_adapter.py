import json

import httpx

from app.core.config import settings
from app.exceptions.base import DomainValidationError
from app.schemas.correction_schema import (
    CorrectionRequest,
    CorrectionResult,
    FeedbackItem,
)


class GeminiCorrectionAdapter:
    provider_name = 'gemini'
    api_version = 'v1beta'
    fallback_models = [
        'gemini-2.5-flash',
        'gemini-2.0-flash',
        'gemini-2.0-flash-lite',
        'gemini-1.5-flash-latest',
    ]

    def __init__(self, model_name: str | None = None) -> None:
        self.model = model_name or settings.gemini_model
        self.timeout_seconds = settings.gemini_timeout_seconds
        self.api_key = settings.gemini_api_key

    def _normalize_model_name(self, model_name: str) -> str:
        return model_name.removeprefix('models/').strip()

    def _build_generate_content_endpoint(self, model_name: str) -> str:
        normalized_model = self._normalize_model_name(model_name)
        return (
            'https://generativelanguage.googleapis.com/'
            f'{self.api_version}/models/{normalized_model}'
            f':generateContent?key={self.api_key}'
        )

    def _build_list_models_endpoint(self) -> str:
        return (
            'https://generativelanguage.googleapis.com/'
            f'{self.api_version}/models?key={self.api_key}'
        )

    def _build_prompt(self, payload: CorrectionRequest) -> str:
        if payload.theme:
            theme_context = f'Theme: {payload.theme}\n\n'
        else:
            theme_context = 'Theme: not provided\n\n'
        return (
            'You are an essay correction assistant. '
            'This is an MVP phase: perform a broad and practical correction '
            '(clarity, cohesion, grammar, argument quality, and conclusion quality). '
            'Always write ALL textual output in Brazilian Portuguese (pt-BR). '
            'Do not return English text. '
            'Read the essay and return only valid JSON with this schema: '
            '{"summary": string, "overall_score": number|null, '
            '"feedback_items": [{"criterion": string, "comment": string, '
            '"suggestion": string|null, "score": number|null}]}. '
            'Keep 3 to 5 feedback items, concise and actionable. '
            'If text quality is too weak, explain minimum improvements needed.\n\n'
            f'{theme_context}'
            f'Essay:\n{payload.essay_text}'
        )

    def _extract_text_output(self, response_json: dict) -> str:
        candidates = response_json.get('candidates', [])
        if not candidates:
            raise DomainValidationError(
                detail='Correction provider returned an empty response',
                status_code=502,
                error_type='provider_error',
                title='Correction provider error',
            )

        parts = candidates[0].get('content', {}).get('parts', [])
        if not parts:
            raise DomainValidationError(
                detail='Correction provider returned an invalid response format',
                status_code=502,
                error_type='provider_error',
                title='Correction provider error',
            )

        text_output = parts[0].get('text', '')
        if not text_output:
            raise DomainValidationError(
                detail='Correction provider returned no text output',
                status_code=502,
                error_type='provider_error',
                title='Correction provider error',
            )

        return text_output

    def _parse_response_payload(self, raw_text: str) -> CorrectionResult:
        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError:
            fallback_feedback = FeedbackItem(
                criterion='Feedback geral',
                comment=raw_text.strip() or 'O provedor não retornou feedback.',
                suggestion='Tente reenviar o texto para análise estruturada.',
            )
            return CorrectionResult(
                provider=self.provider_name,
                model=self.model,
                summary='Resposta não estruturada do provedor',
                overall_score=None,
                feedback_items=[fallback_feedback],
                raw_response=raw_text,
            )

        summary = str(payload.get('summary', 'Correção gerada com sucesso'))
        overall_score = payload.get('overall_score')
        feedback_items_raw = payload.get('feedback_items', [])

        feedback_items: list[FeedbackItem] = []
        for item in feedback_items_raw:
            if not isinstance(item, dict):
                continue
            feedback_items.append(
                FeedbackItem(
                    criterion=str(item.get('criterion', 'Geral')),
                    comment=str(item.get('comment', 'Sem comentário')),
                    suggestion=item.get('suggestion'),
                    score=item.get('score'),
                )
            )

        if not feedback_items:
            feedback_items = [
                FeedbackItem(
                    criterion='Feedback geral',
                    comment='O provedor não retornou itens de feedback estruturados.',
                    suggestion=(
                        'Reenvie o texto com mais contexto e parágrafos completos.'
                    ),
                )
            ]

        return CorrectionResult(
            provider=self.provider_name,
            model=self.model,
            summary=summary,
            overall_score=overall_score,
            feedback_items=feedback_items,
            raw_response=raw_text,
        )

    def _extract_provider_error_detail(self, response: httpx.Response) -> str:
        try:
            payload = response.json()
        except json.JSONDecodeError:
            payload = None

        if isinstance(payload, dict):
            error_data = payload.get('error')
            if isinstance(error_data, dict):
                message = error_data.get('message')
                if isinstance(message, str) and message.strip():
                    return message.strip()

        response_text = response.text.strip()
        if response_text:
            return response_text[:240]
        return 'No detail returned by provider'

    def _list_supported_generate_models(self, client: httpx.Client) -> list[str]:
        try:
            response = client.get(self._build_list_models_endpoint())
            response.raise_for_status()
        except httpx.HTTPError:
            return []

        payload = response.json()
        models = payload.get('models', [])
        supported_models: list[str] = []

        for model in models:
            if not isinstance(model, dict):
                continue
            methods = model.get('supportedGenerationMethods', [])
            if 'generateContent' not in methods:
                continue
            model_name = model.get('name', '')
            if not isinstance(model_name, str):
                continue
            normalized_model = self._normalize_model_name(model_name)
            if normalized_model:
                supported_models.append(normalized_model)

        return supported_models

    def correct_text(self, payload: CorrectionRequest) -> CorrectionResult:
        if not self.api_key:
            raise DomainValidationError(
                detail='Gemini API is not configured',
                status_code=503,
                error_type='service_unavailable',
                title='Service unavailable',
            )

        selected_model = self._normalize_model_name(self.model)
        request_payload = {
            'contents': [
                {
                    'parts': [
                        {
                            'text': self._build_prompt(payload),
                        }
                    ]
                }
            ],
            'generationConfig': {
                'responseMimeType': 'application/json',
            },
        }

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(
                    self._build_generate_content_endpoint(selected_model),
                    json=request_payload,
                )
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise DomainValidationError(
                detail='Correction provider timeout. Try again in a few seconds.',
                status_code=504,
                error_type='provider_timeout_error',
                title='Correction provider unavailable',
            ) from exc
        except httpx.ConnectError as exc:
            raise DomainValidationError(
                detail='Unable to reach correction provider network endpoint',
                status_code=503,
                error_type='provider_connection_error',
                title='Correction provider unavailable',
            ) from exc
        except httpx.HTTPStatusError as exc:
            provider_status = exc.response.status_code
            provider_detail = self._extract_provider_error_detail(exc.response)

            if provider_status == 429:
                detail = (
                    'Gemini quota exceeded for this API key. '
                    'Wait and retry, or update plan/billing limits. '
                    f'Provider message: {provider_detail}'
                )
                raise DomainValidationError(
                    detail=detail,
                    status_code=429,
                    error_type='provider_quota_error',
                    title='Correction provider quota exceeded',
                ) from exc

            if provider_status in {401, 403}:
                detail = (
                    'Gemini authentication failed. '
                    f'Check GEMINI_API_KEY. Provider message: {provider_detail}'
                )
                raise DomainValidationError(
                    detail=detail,
                    status_code=503,
                    error_type='provider_auth_error',
                    title='Correction provider unavailable',
                ) from exc

            if provider_status == 404:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    available_models = self._list_supported_generate_models(client)
                    fallback_candidates = [
                        *self.fallback_models,
                        *available_models,
                    ]

                    attempted_models = {selected_model}
                    for candidate_model in fallback_candidates:
                        normalized_candidate = self._normalize_model_name(
                            candidate_model
                        )
                        if not normalized_candidate:
                            continue
                        if normalized_candidate in attempted_models:
                            continue
                        attempted_models.add(normalized_candidate)
                        try:
                            fallback_response = client.post(
                                self._build_generate_content_endpoint(
                                    normalized_candidate
                                ),
                                json=request_payload,
                            )
                            fallback_response.raise_for_status()
                            selected_model = normalized_candidate
                            response = fallback_response
                            break
                        except httpx.HTTPError:
                            continue
                    else:
                        available_preview = ', '.join(available_models[:5])
                        if not available_preview:
                            available_preview = 'none returned by ListModels'
                        detail = (
                            'Gemini model not found. '
                            f'Check GEMINI_MODEL. Provider message: {provider_detail}. '
                            'Supported models preview: '
                            f'{available_preview}'
                        )
                        raise DomainValidationError(
                            detail=detail,
                            status_code=503,
                            error_type='provider_model_error',
                            title='Correction provider unavailable',
                        ) from exc

                raw_text = self._extract_text_output(response.json())
                parsed_result = self._parse_response_payload(raw_text)
                return parsed_result.model_copy(update={'model': selected_model})

            raise DomainValidationError(
                detail=(
                    f'Correction provider returned HTTP {provider_status}. '
                    f'Detail: {provider_detail}'
                ),
                status_code=502,
                error_type='provider_http_error',
                title='Correction provider unavailable',
            ) from exc
        except httpx.HTTPError as exc:
            raise DomainValidationError(
                detail='Unexpected HTTP client error while calling correction provider',
                status_code=502,
                error_type='provider_http_error',
                title='Correction provider unavailable',
            ) from exc

        raw_text = self._extract_text_output(response.json())
        parsed_result = self._parse_response_payload(raw_text)
        return parsed_result.model_copy(update={'model': selected_model})
