import json

import httpx

from app.core.config import settings
from app.exceptions.base import DomainValidationError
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

        parts.append(f'\nRedação do aluno:\n{payload.essay_text}')
        return '\n'.join(parts)

    def _build_calibration_prompt(
        self,
        payload: CompetencyEvaluationRequest,
        result: CompetencyEvaluationResult,
    ) -> str:
        details_text = '\n'.join(f'- {item}' for item in result.details)
        return (
            'Você é um revisor técnico da Competência 3 do ENEM. '
            'Sua tarefa é preencher um checklist técnico de C3 '
            'para calibrar a nota.\n\n'
            'Regras:\n'
            '- Avalie projeto de texto e argumentação com base em '
            'evidências do texto.\n'
            '- Diferencie: listagem descritiva vs análise aprofundada.\n'
            '- Use os valores da escala ENEM: 0, 40, 80, 120, 160, 200.\n\n'
            'Definições para calibração:\n'
            '- 40: há tema, mas argumentação fraca/inconsistente; predominam '
            'generalizações/listagem, pouca explicação de mecanismos e baixa '
            'progressão lógica.\n'
            '- 80: argumentos pertinentes, porém superficiais; progressão fraca ou '
            'irregular, com pouca análise causal.\n'
            '- 120: tese e argumentos presentes com organização mediana; '
            'desenvolvimento '
            'limitado, mas com alguma progressão e alguma explicação.\n'
            '- 160/200: exigem consistência alta de progressão, aprofundamento e '
            'encadeamento lógico.\n\n'
            f'Tema: {payload.theme or "não informado"}\n\n'
            f'Redação:\n{payload.essay_text}\n\n'
            'Resultado inicial:\n'
            f'- score: {result.score}\n'
            f'- justification: {result.justification or ""}\n'
            f'- details:\n{details_text}\n\n'
            'Responda APENAS JSON válido:\n'
            '{\n'
            '  "thesis_clarity": "clear|partial|absent",\n'
            '  "focus_thematic": "full|partial|distorted",\n'
            '  "logical_progression": "strong|moderate|weak|absent",\n'
            '  "argument_depth": "deep|medium|shallow",\n'
            '  "paragraph_cohesion": "good|irregular|poor",\n'
            '  "listing_without_analysis": true|false,\n'
            '  "causal_chain_coverage": 0|1|2|3|4,\n'
            '  "recommended_score": <0|40|80|120|160|200>,\n'
            '  "reasons": ["<motivo 1>", "<motivo 2>"]\n'
            '}'
        )

    def _derive_score_cap_from_checklist(self, data: dict) -> int | None:
        valid_scores = {0, 40, 80, 120, 160, 200}

        thesis = str(data.get('thesis_clarity', '')).lower().strip()
        focus = str(data.get('focus_thematic', '')).lower().strip()
        progression = str(data.get('logical_progression', '')).lower().strip()
        depth = str(data.get('argument_depth', '')).lower().strip()
        cohesion = str(data.get('paragraph_cohesion', '')).lower().strip()

        listing_without_analysis = bool(data.get('listing_without_analysis', False))

        causal_chain_raw = data.get('causal_chain_coverage', 0)
        try:
            causal_chain = int(causal_chain_raw)
        except (TypeError, ValueError):
            causal_chain = 0

        recommended_raw = data.get('recommended_score')
        try:
            recommended = int(recommended_raw) if recommended_raw is not None else None
        except (TypeError, ValueError):
            recommended = None

        if focus == 'distorted' or progression == 'absent':
            deterministic_cap = 40
        elif depth == 'shallow' and listing_without_analysis and progression == 'weak':
            deterministic_cap = 40
        elif depth == 'shallow' and (listing_without_analysis or cohesion == 'poor'):
            deterministic_cap = 80
        elif progression == 'weak' or cohesion == 'poor':
            deterministic_cap = 80
        elif depth == 'medium' and progression in {'moderate', 'strong'}:
            deterministic_cap = 120
        elif (
            thesis == 'clear'
            and focus == 'full'
            and progression == 'strong'
            and depth == 'deep'
            and cohesion == 'good'
            and causal_chain >= 3
        ):
            deterministic_cap = 200
        elif progression == 'strong' and depth in {'deep', 'medium'}:
            deterministic_cap = 160
        else:
            deterministic_cap = 120

        if recommended in valid_scores:
            deterministic_cap = min(deterministic_cap, recommended)

        if deterministic_cap not in valid_scores:
            return None

        return deterministic_cap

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

    def _calibrate_score(
        self,
        payload: CompetencyEvaluationRequest,
        result: CompetencyEvaluationResult,
        selected_model: str,
    ) -> CompetencyEvaluationResult:
        if result.status != 'evaluated' or result.score is None:
            return result

        if int(result.score) < 160:
            return result

        calibration_payload = {
            'contents': [
                {
                    'parts': [
                        {
                            'text': self._build_calibration_prompt(payload, result),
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
                    json=calibration_payload,
                )
                response.raise_for_status()
        except (httpx.TimeoutException, httpx.ConnectError, httpx.HTTPStatusError):
            return result

        try:
            calibration_raw_text = self._extract_text_output(response.json())
            calibration_data = json.loads(calibration_raw_text)
        except (DomainValidationError, json.JSONDecodeError, TypeError):
            return result

        max_allowed_score = self._derive_score_cap_from_checklist(calibration_data)
        if max_allowed_score is None:
            return result

        if max_allowed_score >= int(result.score):
            return result

        severity = str(calibration_data.get('severity', '')).lower().strip()
        reasons_raw = calibration_data.get('reasons', [])
        reasons = [str(item).lower() for item in reasons_raw if isinstance(item, str)]
        reasons_text = ' '.join(reasons)

        fragility_terms = [
            'superficial',
            'progressão fraca',
            'progressao fraca',
            'desconexo',
            'confuso',
            'pouco claro',
            'explicação parcial',
            'explicacao parcial',
            'descritivo',
            'insuficiente',
        ]

        has_fragility = any(term in reasons_text for term in fragility_terms)
        if severity not in {'moderate', 'high'} and not has_fragility:
            return result

        return self._sanitize_result(
            result.model_copy(update={'score': max_allowed_score})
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

        raw_text = self._extract_text_output(response.json())
        result = self._parse_response(raw_text, selected_model)
        calibrated = self._calibrate_score(payload, result, selected_model)
        return self._sanitize_result(calibrated)
