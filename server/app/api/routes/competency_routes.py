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
    service = CompetencyService(db=db)
    return service.evaluate_single('C1', payload)


@router.post('/c2', response_model=CompetencyEvaluationResult)
def evaluate_competency_c2(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    service = CompetencyService(db=db)
    return service.evaluate_single('C2', payload)


@router.post('/c3', response_model=CompetencyEvaluationResult)
def evaluate_competency_c3(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    service = CompetencyService(db=db)
    return service.evaluate_single('C3', payload)


@router.post('/c4', response_model=CompetencyEvaluationResult)
def evaluate_competency_c4(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    service = CompetencyService(db=db)
    return service.evaluate_single('C4', payload)


@router.post('/c5', response_model=CompetencyEvaluationResult)
def evaluate_competency_c5(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    service = CompetencyService(db=db)
    return service.evaluate_single('C5', payload)


@router.post('/full', response_model=FullCorrectionResult)
def evaluate_all_competencies(
    payload: CompetencyEvaluationRequest, db: Session = Depends(get_db)
):
    service = CompetencyService(db=db)
    return service.full_correction(payload)
