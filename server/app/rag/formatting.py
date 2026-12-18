from __future__ import annotations

from app.rag.interfaces import COMPETENCY_CODES, RetrievedReference

DEFAULT_CHAR_LIMIT = 600

_HEADER = (
    'REFERÊNCIAS (redações do mesmo tema corrigidas por humanos). '
    'Use-as APENAS como calibragem da sua nota; NÃO copie texto nem nota:'
)


def _truncate(text: str | None, limit: int) -> str:
    cleaned = (text or '').strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit].rstrip() + '…'


def format_competency_grounding(
    references: list[RetrievedReference],
    competency_code: str,
    char_limit: int = DEFAULT_CHAR_LIMIT,
) -> str:
    if not references:
        return ''

    lines = ['', _HEADER]
    for index, ref in enumerate(references, start=1):
        score = ref.scores.get(competency_code)
        justification = _truncate(
            ref.justifications.get(competency_code, ''), char_limit
        )
        lines.append(f'- Ref {index}: {competency_code}={score} | "{justification}"')
    return '\n'.join(lines)


def format_judge_grounding(
    references: list[RetrievedReference],
    char_limit: int = DEFAULT_CHAR_LIMIT,
) -> str:
    if not references:
        return ''

    lines = ['', _HEADER]
    for index, ref in enumerate(references, start=1):
        lines.append(f'- Ref {index}:')
        for code in COMPETENCY_CODES:
            score = ref.scores.get(code)
            justification = _truncate(ref.justifications.get(code, ''), char_limit)
            lines.append(f'    {code}={score} | "{justification}"')
    return '\n'.join(lines)
