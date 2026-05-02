from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.competency_schema import (
    CompetencyEvaluationRequest,
    CompetencyEvaluationResult,
    FullCorrectionResult,
)
from app.services.competency_service import CompetencyService

router = APIRouter(prefix='/corrections/competency', tags=['competency'])


@router.post('/c1', response_model=CompetencyEvaluationResult)
def evaluate_competency_c1(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    """Evaluate Competency 1: Norma padrão da língua escrita."""
    service = CompetencyService(db=db)
    return service.evaluate_single('C1', payload)


@router.post('/c2', response_model=CompetencyEvaluationResult)
def evaluate_competency_c2(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    """Evaluate Competency 2: Compreensão da proposta."""
    service = CompetencyService(db=db)
    return service.evaluate_single('C2', payload)


@router.post('/c3', response_model=CompetencyEvaluationResult)
def evaluate_competency_c3(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    """Evaluate Competency 3: Seleção e organização de argumentos."""
    service = CompetencyService(db=db)
    return service.evaluate_single('C3', payload)


@router.post('/c3/essay/{essay_id}', response_model=CompetencyEvaluationResult)
def evaluate_competency_c3_from_essay(essay_id: UUID, db: Session = Depends(get_db)):
    """Evaluate Competency 3 from DB using essay transcription, theme and texts."""
    service = CompetencyService(db=db)
    return service.evaluate_single_from_essay('C3', essay_id)


@router.post('/c4', response_model=CompetencyEvaluationResult)
def evaluate_competency_c4(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    """Evaluate Competency 4: Coesão e mecanismos linguísticos."""
    service = CompetencyService(db=db)
    return service.evaluate_single('C4', payload)


@router.post('/c5', response_model=CompetencyEvaluationResult)
def evaluate_competency_c5(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    """Evaluate Competency 5: Proposta de intervenção."""
    service = CompetencyService(db=db)
    return service.evaluate_single('C5', payload)


@router.post('/full', response_model=FullCorrectionResult)
def evaluate_all_competencies(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    """Evaluate all 5 competencies in cascade and return the aggregated result."""
    service = CompetencyService(db=db)
    return service.full_correction(payload)
