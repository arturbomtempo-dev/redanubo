import logging
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.core.cloudinary import upload_image
from app.core.deps import get_current_staff_user
from app.core.rabbitmq import publish_correction_task
from app.db.dependencies import get_db
from app.models.enums import EssayStatus
from app.schemas.essay_schema import (
    EssayCreateFromTranscription,
    EssayDraftCreate,
    EssayResponse,
    EssayTranscriptionUpdate,
)
from app.services.essay_service import EssayService

logger = logging.getLogger(__name__)

router = APIRouter(prefix='/essays', tags=['essays'])


@router.post(
    '/', response_model=EssayResponse, status_code=http_status.HTTP_201_CREATED
)
def create_essay(
    transcription: str = Form(..., min_length=100),
    user_id: UUID | None = Form(None),
    theme_id: UUID | None = Form(None),
    photo: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    photo_url: str | None = None
    if photo:
        try:
            photo_url = upload_image(photo)
        except HTTPException as exc:
            logger.warning(
                'Cloudinary upload failed (essay will be saved without photo): %s',
                exc.detail,
            )

    data = EssayCreateFromTranscription(
        transcription=transcription,
        user_id=user_id,
        theme_id=theme_id,
        photo_url=photo_url,
    )
    return EssayService(db).create_from_transcription(data)


@router.post(
    '/draft', response_model=EssayResponse, status_code=http_status.HTTP_201_CREATED
)
def create_essay_draft(
    user_id: UUID | None = Form(None),
    theme_id: UUID | None = Form(None),
    photo: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    photo_url: str | None = None
    if photo:
        try:
            photo_url = upload_image(photo)
        except HTTPException as exc:
            logger.warning(
                'Cloudinary upload failed (draft will be saved without photo): %s',
                exc.detail,
            )

    data = EssayDraftCreate(
        user_id=user_id,
        theme_id=theme_id,
        photo_url=photo_url,
    )
    return EssayService(db).create_draft(data)


@router.get('/', response_model=list[EssayResponse])
def get_essays(db: Session = Depends(get_db)):
    service = EssayService(db)
    return service.get_essays_all()


@router.get('/user/{user_id}/dashboard')
def get_student_dashboard(user_id: UUID, db: Session = Depends(get_db)):
    service = EssayService(db)
    return service.get_student_dashboard(user_id)


@router.get('/user/{user_id}')
def get_student_essays(user_id: UUID, db: Session = Depends(get_db)):
    service = EssayService(db)
    return service.get_student_essays(user_id)


@router.get('/{essay_id}', response_model=EssayResponse)
def get_essay(essay_id: UUID, db: Session = Depends(get_db)):
    service = EssayService(db)
    return service.get_essay(essay_id)


@router.patch('/{essay_id}/transcription', response_model=EssayResponse)
def update_transcription(
    essay_id: UUID,
    payload: EssayTranscriptionUpdate,
    db: Session = Depends(get_db),
):
    service = EssayService(db)
    return service.update_transcription(essay_id, payload)


@router.patch('/{essay_id}/submit', response_model=EssayResponse)
def submit_for_correction(essay_id: UUID, db: Session = Depends(get_db)):
    service = EssayService(db)
    essay = service.submit_for_correction(essay_id)
    publish_correction_task(str(essay.id))
    return essay


@router.get('/{essay_id}/correction-results')
def get_correction_results(essay_id: UUID, db: Session = Depends(get_db)):
    service = EssayService(db)
    return service.get_correction_results(essay_id)


@router.get('/{essay_id}/results-released')
def check_essay_results_released(essay_id: UUID, db: Session = Depends(get_db)):
    service = EssayService(db)
    essay = service.get_essay(essay_id)
    return {'released': essay.results_released_at is not None}


@router.post('/{essay_id}/requeue', dependencies=[Depends(get_current_staff_user)])
def requeue_correction(essay_id: UUID, db: Session = Depends(get_db)):
    service = EssayService(db)
    essay = service.get_essay(essay_id)

    if essay.status == EssayStatus.CORRECTED:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail='Essay is already corrected.',
        )
    if essay.status == EssayStatus.SUBMITTED:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail='Essay has not been submitted for correction yet.',
        )

    publish_correction_task(str(essay.id))
    logger.info('Staff re-queued correction for essay %s', essay_id)
    return {'queued': True, 'essay_id': str(essay_id)}
