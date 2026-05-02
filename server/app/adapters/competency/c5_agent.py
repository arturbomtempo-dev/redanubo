import json

import httpx

from app.core.config import settings
from app.exceptions.base import DomainValidationError
from app.schemas.competency_schema import (
    CompetencyEvaluationRequest,
    CompetencyEvaluationResult,
)

_VALID_SCORES = frozenset({0, 40, 80, 120, 160, 200})


class C5Agent:
    """Agent responsible for evaluating Competency 5: Proposta de intervenção."""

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
            'Você é um revisor técnico da Competência 5 do ENEM. '
            'Sua tarefa é preencher um checklist técnico de C5 '
            'para calibrar a nota.\n\n'
            'Regras:\n'
            '- Avalie exclusivamente a proposta de intervenção com base '
            'em evidências do texto.\n'
            '- Verifique a presença dos 5 elementos obrigatórios: agente, ação, '
            'modo/meio, finalidade (efeito) e detalhamento.\n'
            '- Diferencie: proposta concreta vs proposta vaga/genérica.\n'
            '- Considere a viabilidade, clareza e relação com os problemas do texto.\n'
            '- Use os valores da escala ENEM: 0, 40, 80, 120, 160, 200.\n\n'
            'Definições para calibração:\n'
            '- 40: há tentativa de proposta, mas muito vaga/genérica; '
            'elementos ausentes ou mal definidos; agente nulo ou ação pouco clara.\n'
            '- 80: proposta parcialmente estruturada; apresenta alguns elementos, '
            'mas com lacunas importantes ou pouca clareza/viabilidade.\n'
            '- 120: proposta compreensível com vários elementos presentes, '
            'mas ainda com limitações de detalhamento ou precisão.\n'
            '- 160/200: exigem proposta completa, detalhada, viável e bem articulada '
            'com os problemas discutidos no texto.\n\n'
            f'Tema: {payload.theme or "não informado"}\n\n'
            f'Redação:\n{payload.essay_text}\n\n'
            'Resultado inicial:\n'
            f'- score: {result.score}\n'
            f'- justification: {result.justification or ""}\n'
            f'- details:\n{details_text}\n\n'
            'Responda APENAS JSON válido:\n'
            '{\n'
            '  "agent_present": true|false,\n'
            '  "action_present": true|false,\n'
            '  "mode_present": true|false,\n'
            '  "purpose_present": true|false,\n'
            '  "detail_present": true|false,\n'
            '  "agent_type": "specific|generic|null",\n'
            '  "action_quality": "clear|vague|absent",\n'
            '  "intervention_completeness": "complete|partial|insufficient|absent",\n'
            '  "feasibility": "high|medium|low|unrealistic",\n'
            '  "human_rights_respect": true|false,\n'
            '  "linked_to_arguments": true|false,\n'
            '  "recommended_score": <0|40|80|120|160|200>,\n'
            '  "reasons": ["<motivo 1>", "<motivo 2>"]\n'
            '}'
        )

    def _extract_text_output(self, response_json: dict) -> str:
        candidates = response_json.get('candidates', [])
        if not candidates:
            raise DomainValidationError(
                detail='C5 agent: provider returned empty response',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        parts = candidates[0].get('content', {}).get('parts', [])
        if not parts:
            raise DomainValidationError(
                detail='C5 agent: provider returned invalid response format',
                status_code=502,
                error_type='provider_error',
                title='Competency provider error',
            )
        text_output = parts[0].get('text', '')
        if not text_output:
            raise DomainValidationError(
                detail='C5 agent: provider returned no text output',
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

    def _derive_score_cap_from_checklist(
        self,
        data: dict,
    ) -> int | None:
        agent_present = bool(data.get('agent_present', False))
        action_present = bool(data.get('action_present', False))
        mode_present = bool(data.get('mode_present', False))
        purpose_present = bool(data.get('purpose_present', False))
        detail_present = bool(data.get('detail_present', False))

        agent_type = str(data.get('agent_type', '')).lower().strip()

        action_quality = str(data.get('action_quality', '')).lower().strip()

        completeness = str(data.get('intervention_completeness', '')).lower().strip()

        feasibility = str(data.get('feasibility', '')).lower().strip()

        human_rights_respect = bool(data.get('human_rights_respect', True))

        linked_to_arguments = bool(data.get('linked_to_arguments', False))

        count_present = sum(
            [
                agent_present,
                action_present,
                mode_present,
                purpose_present,
                detail_present,
            ]
        )

        recommended_raw = data.get('recommended_score')

        try:
            recommended = int(recommended_raw) if recommended_raw is not None else None
        except (TypeError, ValueError):
            recommended = None

        # ---------------------------------------------------------
        # CALIBRAGEM MAIS FLEXÍVEL E PRÓXIMA DO ENEM REAL
        # ---------------------------------------------------------

        # Violação de direitos humanos
        if not human_rights_respect:
            deterministic_cap = 0

        # Sem proposta
        elif completeness == 'absent' and count_present == 0:
            deterministic_cap = 0

        # Proposta extremamente fraca
        elif completeness == 'insufficient' and count_present <= 2:
            deterministic_cap = 40

        # Proposta superficial
        elif completeness == 'partial' and count_present <= 3:
            deterministic_cap = 80

        # Proposta razoável
        elif count_present >= 4:
            # Todos os elementos presentes
            if count_present == 5:
                # Excelente proposta
                if (
                    detail_present
                    and linked_to_arguments
                    and action_quality == 'clear'
                    and feasibility in {'high', 'medium'}
                    and agent_type == 'specific'
                ):
                    deterministic_cap = 200

                # Boa proposta, mas sem refinamento máximo
                else:
                    deterministic_cap = 160

            # Quatro elementos presentes
            else:
                deterministic_cap = 120

        # Fallback
        else:
            deterministic_cap = 120

        # Nunca aumentar acima da recomendação do modelo
        if recommended in _VALID_SCORES:
            deterministic_cap = min(
                deterministic_cap,
                recommended,
            )

        return deterministic_cap if deterministic_cap in _VALID_SCORES else None

    def _calibrate_score(
        self,
        payload: CompetencyEvaluationRequest,
        result: CompetencyEvaluationResult,
        selected_model: str,
    ) -> CompetencyEvaluationResult:
        if result.status != 'evaluated' or result.score is None:
            return result

        if result.score is None:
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
        if max_allowed_score is None or max_allowed_score >= int(result.score):
            return result

        action_quality = str(calibration_data.get('action_quality', '')).lower().strip()
        agent_type = str(calibration_data.get('agent_type', '')).lower().strip()
        completeness = (
            str(calibration_data.get('intervention_completeness', '')).lower().strip()
        )
        feasibility = str(calibration_data.get('feasibility', '')).lower().strip()

        detail_present = bool(calibration_data.get('detail_present', False))
        linked_to_arguments = bool(calibration_data.get('linked_to_arguments', False))
        human_rights_respect = bool(calibration_data.get('human_rights_respect', True))

        has_fragility = (
            not human_rights_respect
            or completeness in {'absent', 'insufficient', 'partial'}
            or action_quality in {'vague', 'absent'}
            or agent_type in {'generic', 'null'}
            or not detail_present
            or not linked_to_arguments
            or feasibility in {'low', 'unrealistic'}
        )

        if not has_fragility:
            return result

        return result.model_copy(update={'score': max_allowed_score})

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
                    'Módulo de avaliação da competência 5 ainda não implementado.'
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
                detail='C5 agent timeout. Try again in a few seconds.',
                status_code=504,
                error_type='provider_timeout_error',
                title='Competency provider unavailable',
            ) from exc
        except httpx.ConnectError as exc:
            raise DomainValidationError(
                detail='Unable to reach C5 agent provider',
                status_code=503,
                error_type='provider_connection_error',
                title='Competency provider unavailable',
            ) from exc
        except httpx.HTTPStatusError as exc:
            provider_status = exc.response.status_code
            if provider_status == 429:
                raise DomainValidationError(
                    detail='C5 agent provider rate limit exceeded (HTTP 429).',
                    status_code=429,
                    error_type='provider_rate_limit_error',
                    title='Competency provider rate limited',
                ) from exc
            raise DomainValidationError(
                detail=f'C5 agent provider returned HTTP {provider_status}',
                status_code=502,
                error_type='provider_http_error',
                title='Competency provider error',
            ) from exc

        raw_text = self._extract_text_output(response.json())
        result = self._parse_response(raw_text, selected_model)
        return self._calibrate_score(payload, result, selected_model)
