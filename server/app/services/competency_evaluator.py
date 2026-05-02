from typing import Protocol

from app.schemas.correction_schema import CompetencyResult, CorrectionRequest


class CompetencyEvaluator(Protocol):
    def evaluate(self, payload: CorrectionRequest) -> list[CompetencyResult]: ...


class DefaultCompetencyEvaluator:
    def evaluate(self, payload: CorrectionRequest) -> list[CompetencyResult]:
        return [
            CompetencyResult(
                competency_code='C1',
                title='Norma padrão da língua escrita',
                status='pending_module',
                notes='Módulo ainda não implementado',
            ),
            CompetencyResult(
                competency_code='C2',
                title='Compreensão da proposta',
                status='pending_module',
                notes='Módulo ainda não implementado',
            ),
            CompetencyResult(
                competency_code='C3',
                title='Seleção e organização de argumentos',
                status='pending_module',
                notes='Módulo ainda não implementado',
            ),
            CompetencyResult(
                competency_code='C4',
                title='Coesão e mecanismos linguísticos',
                status='pending_module',
                notes='Módulo ainda não implementado',
            ),
            CompetencyResult(
                competency_code='C5',
                title='Proposta de intervenção',
                status='pending_module',
                notes='Módulo ainda não implementado',
            ),
        ]
