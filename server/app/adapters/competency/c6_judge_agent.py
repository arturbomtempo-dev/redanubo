import json

import httpx

from app.core.config import settings
from app.rag.formatting import format_judge_grounding
from app.schemas.competency_schema import (
    CompetencyEvaluationRequest,
    CompetencyEvaluationResult,
    JudgeEvaluationResult,
)

_VALID_SCORE_VALUES = {0, 40, 80, 120, 160, 200}
_COMPETENCY_CODES = ('C1', 'C2', 'C3', 'C4', 'C5')


class C6JudgeAgent:
    """LLM-as-a-Judge agent that audits C1-C5 scores before final grading."""

    provider_name = 'gemini'
    api_version = 'v1beta'

    def __init__(self, model_name: str | None = None) -> None:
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
        competency_results: list[CompetencyEvaluationResult],
    ) -> str:
        lines = [
            'Você é um avaliador técnico especialista no ENEM.',
            (
                'Sua tarefa é atuar como LLM-as-a-Judge para revisar '
                'as notas já atribuídas'
            ),
            'pelos agentes C1-C5.',
            '',
            'Regras obrigatórias:',
            '- Não gere nova correção do zero.',
            '- Revise apenas a consistência e a adequação das notas atuais.',
            '- Use APENAS os valores válidos de score: 0, 40, 80, 120, 160, 200.',
            '- Só ajuste quando houver evidência clara de desalinhamento.',
            '- Mantenha objetividade e justificativa curta.',
            '',
            f'Tema: {payload.theme or "não informado"}',
            '',
            'Redação:',
            payload.essay_text,
            '',
            'Resultados recebidos dos agentes:',
        ]

        for result in competency_results:
            lines.extend(
                [
                    f'- {result.competency_code}:',
                    f'  score={result.score}',
                    f'  status={result.status}',
                    f'  justification={result.justification or ""}',
                    f'  details={"; ".join(result.details) if result.details else ""}',
                ]
            )

        judge_grounding = format_judge_grounding(
            payload.rag_references,
            char_limit=settings.rag_justification_char_limit,
        )
        if judge_grounding:
            lines.append(judge_grounding)

        lines.extend(
            [
                '',
                'Responda APENAS em JSON válido no formato:',
                '{',
                '  "scores": {',
                '    "C1": <0|40|80|120|160|200>,',
                '    "C2": <0|40|80|120|160|200>,',
                '    "C3": <0|40|80|120|160|200>,',
                '    "C4": <0|40|80|120|160|200>,',
                '    "C5": <0|40|80|120|160|200>',
                '  },',
                '  "rationale": "<justificativa geral do julgamento em pt-BR>"',
                '}',
            ]
        )
        return '\n'.join(lines)

    def _has_score_adjustment(
        self,
        competency_results: list[CompetencyEvaluationResult],
        suggested_scores: dict[str, int],
    ) -> bool:
        original_scores = self._extract_scores_from_results(competency_results)
        return any(
            suggested_scores.get(code) != original_scores.get(code)
            for code in _COMPETENCY_CODES
        )

    def _extract_text_output(self, response_json: dict) -> str | None:
        candidates = response_json.get('candidates', [])
        if not candidates:
            return None

        parts = candidates[0].get('content', {}).get('parts', [])
        if not parts:
            return None

        text_output = parts[0].get('text', '')
        return text_output or None

    def _normalize_score(self, value: object) -> int | None:
        try:
            parsed = int(float(str(value).strip()))
        except (TypeError, ValueError):
            return None
        return parsed if parsed in _VALID_SCORE_VALUES else None

    def _snap_to_valid_score(self, value: int) -> int:
        return min(_VALID_SCORE_VALUES, key=lambda item: abs(item - value))

    def _extract_scores_from_results(
        self,
        competency_results: list[CompetencyEvaluationResult],
    ) -> dict[str, int]:
        scores: dict[str, int] = {}
        for code in _COMPETENCY_CODES:
            result = next(
                (item for item in competency_results if item.competency_code == code),
                None,
            )
            if not result or result.score is None:
                scores[code] = 0
                continue
            current = int(result.score)
            scores[code] = (
                current
                if current in _VALID_SCORE_VALUES
                else self._snap_to_valid_score(current)
            )
        return scores

    def _build_mock_fallback_judgment(
        self,
        competency_results: list[CompetencyEvaluationResult],
        reason: str,
    ) -> JudgeEvaluationResult:
        return JudgeEvaluationResult(
            status='evaluated',
            adjusted=False,
            rationale=reason,
            provider='mock_fallback',
            model=None,
            suggested_scores=self._extract_scores_from_results(competency_results),
        )

    def evaluate(
        self,
        payload: CompetencyEvaluationRequest,
        competency_results: list[CompetencyEvaluationResult],
    ) -> JudgeEvaluationResult:
        if not self.api_key:
            if settings.use_mock_fallback:
                return self._build_mock_fallback_judgment(
                    competency_results,
                    'Judge mock fallback: Gemini API key not configured.',
                )
            return JudgeEvaluationResult(
                status='skipped_no_api_key',
                adjusted=False,
                rationale='Judge agent skipped: Gemini API key is not configured.',
                provider=None,
                model=None,
            )

        selected_model = self._normalize_model_name(self.model)
        request_payload = {
            'contents': [
                {
                    'parts': [
                        {
                            'text': self._build_prompt(payload, competency_results),
                        }
                    ]
                }
            ],
            'generationConfig': {
                'responseMimeType': 'application/json',
                'temperature': 0.0,
            },
        }

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(
                    self._build_endpoint(selected_model),
                    json=request_payload,
                )
                response.raise_for_status()
        except (httpx.TimeoutException, httpx.ConnectError, httpx.HTTPStatusError):
            if settings.use_mock_fallback:
                return self._build_mock_fallback_judgment(
                    competency_results,
                    'Judge mock fallback: Gemini provider unavailable.',
                )
            return JudgeEvaluationResult(
                status='judge_provider_error',
                adjusted=False,
                rationale='Judge agent failed to reach provider. Original scores kept.',
                provider=self.provider_name,
                model=selected_model,
            )

        raw_text = self._extract_text_output(response.json())
        if not raw_text:
            if settings.use_mock_fallback:
                return self._build_mock_fallback_judgment(
                    competency_results,
                    'Judge mock fallback: provider returned empty output.',
                )
            return JudgeEvaluationResult(
                status='judge_empty_response',
                adjusted=False,
                rationale='Judge agent returned empty output. Original scores kept.',
                provider=self.provider_name,
                model=selected_model,
            )

        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError:
            if settings.use_mock_fallback:
                return self._build_mock_fallback_judgment(
                    competency_results,
                    'Judge mock fallback: provider returned invalid JSON.',
                )
            return JudgeEvaluationResult(
                status='judge_parse_error',
                adjusted=False,
                rationale='Judge agent returned invalid JSON. Original scores kept.',
                provider=self.provider_name,
                model=selected_model,
            )

        scores_raw = data.get('scores')
        if not isinstance(scores_raw, dict):
            if settings.use_mock_fallback:
                return self._build_mock_fallback_judgment(
                    competency_results,
                    'Judge mock fallback: provider returned invalid schema.',
                )
            return JudgeEvaluationResult(
                status='judge_invalid_schema',
                adjusted=False,
                rationale='Judge agent returned invalid schema. Original scores kept.',
                provider=self.provider_name,
                model=selected_model,
            )

        normalized_scores: dict[str, int] = {}
        for code in _COMPETENCY_CODES:
            normalized = self._normalize_score(scores_raw.get(code))
            if normalized is None:
                if settings.use_mock_fallback:
                    return self._build_mock_fallback_judgment(
                        competency_results,
                        'Judge mock fallback: provider returned invalid scores.',
                    )
                return JudgeEvaluationResult(
                    status='judge_invalid_scores',
                    adjusted=False,
                    rationale=(
                        'Judge agent returned invalid score values. '
                        'Original scores kept.'
                    ),
                    provider=self.provider_name,
                    model=selected_model,
                )
            normalized_scores[code] = normalized

        rationale = str(data.get('rationale') or '').strip() or None
        return JudgeEvaluationResult(
            status='evaluated',
            adjusted=self._has_score_adjustment(competency_results, normalized_scores),
            rationale=rationale,
            provider=self.provider_name,
            model=selected_model,
            suggested_scores=normalized_scores,
        )
