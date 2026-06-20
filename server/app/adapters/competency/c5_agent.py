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


class C5Agent:
    competency_code = 'C5'
    competency_title = 'Proposta de intervenção'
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

    def _build_prompt(
        self,
        payload: CompetencyEvaluationRequest,
    ) -> str:
        parts = [self.prompt_content]

        if payload.theme:
            parts.append(f'\nTema:\n{payload.theme}')

        if payload.motivational_texts:
            parts.append('\nTextos motivadores:')

            for index, text in enumerate(
                payload.motivational_texts,
                start=1,
            ):
                parts.append(f'\nTexto {index}:\n{text}')

        grounding = format_competency_grounding(
            payload.rag_references,
            self.competency_code,
            char_limit=settings.rag_justification_char_limit,
        )
        if grounding:
            parts.append(grounding)

        parts.append(f'\nRedação do aluno:\n{payload.essay_text}')

        parts.append(
            """
IMPORTANTE:
- Retorne APENAS JSON válido.
- NÃO use markdown.
- NÃO use ```json.
- NÃO explique nada fora do JSON.
"""
        )

        return '\n'.join(parts)

    def _extract_text_output(self, response_json: dict) -> str:
        candidates = response_json.get('candidates', [])

        if not candidates:
            raise DomainValidationError(
                detail='C5 agent returned empty response',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )

        parts = candidates[0].get('content', {}).get('parts', [])

        if not parts:
            raise DomainValidationError(
                detail='C5 agent invalid provider response',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )

        text_output = parts[0].get('text', '').strip()

        if not text_output:
            raise DomainValidationError(
                detail='C5 agent returned empty text',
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
        text = str(value or '').strip()

        if len(text) <= self.max_justification_length:
            return text

        return text[: self.max_justification_length - 3] + '...'

    def _normalize_detail(self, detail: str) -> str:
        return (
            detail.strip()
            .lower()
            .replace('ç', 'c')
            .replace('ã', 'a')
            .replace('á', 'a')
            .replace('à', 'a')
        )

    def _extract_elements(
        self,
        details: list[str],
    ) -> dict[str, bool]:
        elements = {
            'agente': False,
            'acao': False,
            'modo': False,
            'finalidade': False,
            'detalhamento': False,
        }

        for detail in details:
            normalized = self._normalize_detail(detail)

            if normalized.startswith('agente:'):
                elements['agente'] = True

            elif normalized.startswith('acao:'):
                elements['acao'] = True

            elif (
                normalized.startswith('modo/meio:')
                or normalized.startswith('meio:')
                or normalized.startswith('modo:')
            ):
                elements['modo'] = True

            elif (
                normalized.startswith('finalidade:')
                or normalized.startswith('efeito:')
                or normalized.startswith('objetivo:')
            ):
                elements['finalidade'] = True

            elif normalized.startswith('detalhamento:'):
                elements['detalhamento'] = True

        return elements

    def _violates_human_rights(
        self,
        details: list[str],
    ) -> bool:
        for detail in details:
            normalized = self._normalize_detail(detail)

            if 'direitos humanos' in normalized:
                if (
                    'fere' in normalized
                    or 'viola' in normalized
                    or 'desrespeita' in normalized
                ):
                    return True

        return False

    def _validate_score_consistency(
        self,
        score: int | None,
        details: list[str],
    ) -> int | None:
        if score is None:
            return None

        if self._violates_human_rights(details):
            return 0

        elements = self._extract_elements(details)

        total = sum(elements.values())

        logger.info('C5 ELEMENTS FOUND: %s', elements)

        # 200 só com TODOS os elementos
        if total == 5:
            return min(score, 200)

        # 160 com 4 elementos
        if total == 4:
            return min(score, 160)

        # 120 com 3 elementos
        if total == 3:
            return min(score, 120)

        # 80 com 2 elementos
        if total == 2:
            return min(score, 80)

        # 40 com 1 elemento
        if total == 1:
            return min(score, 40)

        return 0

    def _clean_json_response(self, text: str) -> str:
        text = text.strip()

        if text.startswith('```json'):
            text = text.replace('```json', '', 1)

        if text.startswith('```'):
            text = text.replace('```', '', 1)

        if text.endswith('```'):
            text = text[:-3]

        return text.strip()

    def _parse_response(
        self,
        raw_text: str,
        selected_model: str,
    ) -> CompetencyEvaluationResult:
        logger.info('C5 RAW RESPONSE: %s', raw_text)

        cleaned = self._clean_json_response(raw_text)

        try:
            data = json.loads(cleaned)

        except json.JSONDecodeError:
            logger.exception('C5 JSON parse error')

            return CompetencyEvaluationResult(
                competency_code=self.competency_code,
                title=self.competency_title,
                score=None,
                status='parse_error',
                justification=cleaned,
                details=[],
                provider=self.provider_name,
                model=selected_model,
            )

        score = self._normalize_score(data.get('score'))

        justification = self._sanitize_justification(data.get('justification'))

        details = [
            str(item).strip()
            for item in data.get('details', [])
            if isinstance(item, str)
        ]

        score = self._validate_score_consistency(
            score,
            details,
        )

        status = 'evaluated'

        if score is None:
            status = 'parse_error'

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
        self,
        payload: CompetencyEvaluationRequest,
    ) -> CompetencyEvaluationResult:
        if not self.prompt_content:
            return CompetencyEvaluationResult(
                competency_code=self.competency_code,
                title=self.competency_title,
                score=None,
                status='pending_module',
                justification='Prompt da competência 5 não encontrado.',
                details=[],
                provider=None,
                model=None,
            )

        if not self.api_key:
            raise DomainValidationError(
                detail='Gemini API key not configured',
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
                'temperature': 0.0,
                'topP': 0.1,
                'responseMimeType': 'application/json',
            },
        }

        try:
            with httpx.Client(
                timeout=self.timeout_seconds,
            ) as client:
                response = client.post(
                    self._build_endpoint(selected_model),
                    json=request_payload,
                )

                logger.info(
                    'C5 GEMINI STATUS: %s',
                    response.status_code,
                )

                response.raise_for_status()

        except httpx.TimeoutException as exc:
            raise DomainValidationError(
                detail='C5 provider timeout',
                status_code=504,
                error_type='provider_timeout_error',
                title='Competency provider unavailable',
            ) from exc

        except httpx.ConnectError as exc:
            raise DomainValidationError(
                detail='Unable to connect to Gemini',
                status_code=503,
                error_type='provider_connection_error',
                title='Competency provider unavailable',
            ) from exc

        except httpx.HTTPStatusError as exc:
            logger.exception(
                'C5 GEMINI HTTP ERROR: %s',
                exc.response.text,
            )

            raise DomainValidationError(
                detail=f'Gemini returned HTTP {exc.response.status_code}',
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
