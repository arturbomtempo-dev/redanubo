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
    """
    Save a transcribed essay text to the database.

    Accepts multipart/form-data with the following fields:
    - transcription: Full transcribed text (required, min 100 characters).
    - user_id: UUID of the student who owns this essay (optional).
    - theme_id: UUID of the associated writing theme (optional).
    - photo: Original essay image file to be uploaded to Cloudinary (optional).

    If a photo is provided, an upload to Cloudinary is attempted and the resulting
    URL is stored in photo_url. If the upload fails, the essay is still saved
    without the photo URL — the transcription is the critical data.
    Returns the created essay UUID for subsequent calls.
    """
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
    """
    Create an essay draft without transcription text.

    Used when automatic transcription (OCR) fails and the user needs to
    type the essay manually on the review page. The photo is still uploaded
    to Cloudinary so the user can reference it while typing.
    """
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
    """
    Retrieve all essays in the system, ordered by submission date (most recent first).

    This endpoint returns summaries of all essays without content filtering.
    """
    service = EssayService(db)
    return service.get_essays_all()


@router.get('/user/{user_id}/dashboard')
def get_student_dashboard(user_id: UUID, db: Session = Depends(get_db)):
    """
    Return dashboard statistics for a student.

    Only essays with ``results_released_at`` set (released by staff) are
    considered, preventing score spoilers for unreleased corrections.

    Returns:
    - total_released: count of released essays
    - average_score: mean total score across released essays
    - best_score: highest total score
    - essays_over_time: list ordered by release date for the line chart
    - competency_averages: mean score per competency (C1-C5) for the bar chart
    """
    service = EssayService(db)
    return service.get_student_dashboard(user_id)


@router.get('/user/{user_id}')
def get_student_essays(user_id: UUID, db: Session = Depends(get_db)):
    """
    Retrieve all essays belonging to a specific student, with theme title.

    Returns essays ordered by submission date (most recent first).
    Used by the student's Notas page to display their essay history.
    """
    service = EssayService(db)
    return service.get_student_essays(user_id)


@router.get('/{essay_id}', response_model=EssayResponse)
def get_essay(essay_id: UUID, db: Session = Depends(get_db)):
    """
    Retrieve a saved essay by its UUID.

    Returns all fields including the current transcription text and status.
    """
    service = EssayService(db)
    return service.get_essay(essay_id)


@router.patch('/{essay_id}/transcription', response_model=EssayResponse)
def update_transcription(
    essay_id: UUID,
    payload: EssayTranscriptionUpdate,
    db: Session = Depends(get_db),
):
    """
    Update the transcription text of a SUBMITTED essay.

    The user reviews the auto-transcribed text and may correct typos, fix
    paragraph breaks or adjust content before sending to the correction agents.
    Only essays with status SUBMITTED can be edited. Once submitted for
    correction (UNDER_REVIEW), the text is locked.

    Request body (JSON):
    - transcription: The revised full essay text.
    """
    service = EssayService(db)
    return service.update_transcription(essay_id, payload)


@router.patch('/{essay_id}/submit', response_model=EssayResponse)
def submit_for_correction(essay_id: UUID, db: Session = Depends(get_db)):
    """
    Submit a SUBMITTED essay for competency correction.

    Changes status from SUBMITTED to UNDER_REVIEW, locking the transcription
    text. A correction task is published to the RabbitMQ queue so the worker
    can process it asynchronously via the competency agents (C1–C5).

    Returns the updated essay with status UNDER_REVIEW.
    """
    service = EssayService(db)
    essay = service.submit_for_correction(essay_id)
    publish_correction_task(str(essay.id))
    return essay


@router.get('/{essay_id}/correction-results')
def get_correction_results(essay_id: UUID, db: Session = Depends(get_db)):
    """
    Retrieve stored correction results for an essay.

    Returns the competency scores saved during the correction process.
    If no correction exists yet, returns an empty list.
    """
    service = EssayService(db)
    return service.get_correction_results(essay_id)


@router.get('/{essay_id}/results-released')
def check_essay_results_released(essay_id: UUID, db: Session = Depends(get_db)):
    """
    Check whether correction results have been released for a specific essay.

    Uses the essay-level ``results_released_at`` field. An essay that was
    submitted and corrected after a previous theme release will return
    ``released: false`` until the employee releases again.

    Returns ``{ "released": true/false }``.
    """
    service = EssayService(db)
    essay = service.get_essay(essay_id)
    return {'released': essay.results_released_at is not None}


@router.post('/{essay_id}/requeue', dependencies=[Depends(get_current_staff_user)])
def requeue_correction(essay_id: UUID, db: Session = Depends(get_db)):
    """
    Re-enqueue a stuck essay for correction (staff only).

    Use this when an essay is permanently stuck in UNDER_REVIEW because its
    correction message was discarded from RabbitMQ after too many failures.
    Publishes a new correction task without changing the essay status.
    """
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
