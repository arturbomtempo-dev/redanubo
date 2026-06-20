from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.core.deps import get_current_teacher_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.teacher_schema import (
    CompetencyScoreUpdateRequest,
    CompetencyScoreUpdateResponse,
    ObservationCreateRequest,
    ObservationResponse,
    ObservationUpdateRequest,
    TeacherDashboardResponse,
    TeacherEssayDetailResponse,
    TeacherEssayListResponse,
)
from app.services.teacher_correction_service import TeacherCorrectionService

router = APIRouter(prefix='/teacher', tags=['teacher'])


@router.get('/corrections', response_model=TeacherEssayListResponse)
def list_corrections(
    student_name: str | None = Query(None),
    theme_id: UUID | None = Query(None),
    week_number: int | None = Query(None, ge=1),
    submitted_from: date | None = Query(None),
    submitted_to: date | None = Query(None),
    results_released: bool | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=1000),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    return TeacherCorrectionService(db).list_corrections(
        student_name=student_name,
        theme_id=theme_id,
        week_number=week_number,
        submitted_from=submitted_from,
        submitted_to=submitted_to,
        results_released=results_released,
        page=page,
        page_size=page_size,
    )


@router.get('/dashboard', response_model=TeacherDashboardResponse)
def get_dashboard_metrics(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    return TeacherCorrectionService(db).get_dashboard_metrics()


@router.patch(
    '/competency-scores/{score_id}',
    response_model=CompetencyScoreUpdateResponse,
)
def update_competency_score(
    score_id: UUID,
    payload: CompetencyScoreUpdateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    return TeacherCorrectionService(db).update_competency_score(score_id, payload)


@router.post(
    '/competency-scores/{score_id}/observations',
    response_model=ObservationResponse,
    status_code=http_status.HTTP_201_CREATED,
)
def add_observation(
    score_id: UUID,
    payload: ObservationCreateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    return TeacherCorrectionService(db).add_observation(score_id, payload)


@router.patch('/observations/{observation_id}', response_model=ObservationResponse)
def update_observation(
    observation_id: UUID,
    payload: ObservationUpdateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    return TeacherCorrectionService(db).update_observation(observation_id, payload)


@router.delete(
    '/observations/{observation_id}',
    status_code=http_status.HTTP_204_NO_CONTENT,
)
def delete_observation(
    observation_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    TeacherCorrectionService(db).delete_observation(observation_id)


@router.get('/essays/{essay_id}', response_model=TeacherEssayDetailResponse)
def get_essay_detail(
    essay_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    return TeacherCorrectionService(db).get_essay_detail(essay_id)


@router.delete('/competency-scores/{score_id}/observations')
def delete_all_observations(
    score_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    deleted = TeacherCorrectionService(db).delete_all_observations(score_id)
    return {'deleted_count': deleted}
