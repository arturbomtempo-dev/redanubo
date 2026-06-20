from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.core.cloudinary import upload_image
from app.core.deps import (
    get_current_staff_user,
    get_current_teacher_user,
    get_current_user,
)
from app.db.dependencies import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.theme_schema import (
    BulkReleaseRequest,
    ThemeCreate,
    ThemeReleaseStatusResponse,
    ThemeResponse,
    ThemeStatusUpdate,
    ThemeUpdate,
)
from app.services.theme_service import ThemeService

router = APIRouter(prefix='/themes', tags=['themes'])

ALLOWED_IMAGE_CONTENT_TYPES = {'image/jpeg', 'image/png', 'image/webp'}


@router.post(
    '/', response_model=ThemeResponse, status_code=http_status.HTTP_201_CREATED
)
def create_theme(
    payload: ThemeCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    """
    Create a new essay theme with optional axes and motivational texts.

    Request body (JSON):
    - title: Theme title (required)
    - week_number: Manual week number (required)
    - release_date: Theme release date (required)
    - due_date: Theme due date (required)
    - user_id: Optional UUID of the teacher creating the theme
    - axis_ids: List of axis UUIDs to associate (must already exist)
    - motivational_texts: List of { title?, content } objects
    - is_active: Theme visibility flag
    """
    return ThemeService(db).create_theme(payload)


@router.post('/motivational-image', status_code=http_status.HTTP_201_CREATED)
def upload_motivational_image(
    image: UploadFile = File(...),
    _: User = Depends(get_current_teacher_user),
):
    """
    Upload an image to be used as an image-kind motivational text.

    Returns the hosted image URL, which the client then sends back inside the
    theme payload (as ``image_url`` of a motivational text with kind IMAGE).
    """
    if image.content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail='Uploaded file must be a JPEG, PNG or WebP image.',
        )
    return {'image_url': upload_image(image)}


@router.get('/', response_model=list[ThemeResponse])
def get_themes(
    active_only: bool | None = Query(None),
    week_number: int | None = Query(None, ge=1),
    release_date_from: date | None = Query(None),
    release_date_to: date | None = Query(None),
    due_date_from: date | None = Query(None),
    due_date_to: date | None = Query(None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List themes with optional status/date/week filters."""
    return ThemeService(db).get_themes(
        current_user_role=current_user.role,
        active_only=active_only,
        week_number=week_number,
        release_date_from=release_date_from,
        release_date_to=release_date_to,
        due_date_from=due_date_from,
        due_date_to=due_date_to,
        page=page,
        page_size=page_size,
    )


@router.get(
    '/release-status',
    response_model=list[ThemeReleaseStatusResponse],
)
def get_themes_release_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user),
):
    """
    List themes that have corrected essays, along with their release status.

    Staff-only endpoint used by the result release dashboard.
    """
    return ThemeService(db).get_themes_release_status()


@router.patch(
    '/release-results/bulk',
    response_model=list[ThemeReleaseStatusResponse],
)
def bulk_release_theme_results(
    payload: BulkReleaseRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user),
):
    """
    Release correction results for multiple themes at once.

    Skips themes that have already been released.
    """
    return ThemeService(db).bulk_release_results(payload.theme_ids, current_user.id)


@router.get('/{theme_id}', response_model=ThemeResponse)
def get_theme(
    theme_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single theme with its axes and motivational texts."""
    only_active = current_user.role in {UserRole.STUDENT, UserRole.ALUMNI}
    return ThemeService(db).get_theme(theme_id, only_active=only_active)


@router.patch('/{theme_id}', response_model=ThemeResponse)
def update_theme(
    theme_id: UUID,
    payload: ThemeUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    """
    Partially update a theme's scalar fields, axes and motivational texts.
    """
    return ThemeService(db).update_theme(theme_id, payload)


@router.patch('/{theme_id}/status', response_model=ThemeResponse)
def update_theme_status(
    theme_id: UUID,
    payload: ThemeStatusUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    """Activate or deactivate a theme."""
    return ThemeService(db).update_theme_status(theme_id, payload)


@router.delete('/{theme_id}', status_code=http_status.HTTP_204_NO_CONTENT)
def delete_theme(
    theme_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    """Delete a theme and all its linked axes and motivational texts."""
    ThemeService(db).delete_theme(theme_id)


@router.patch(
    '/{theme_id}/release-results',
    response_model=ThemeReleaseStatusResponse,
)
def release_theme_results(
    theme_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user),
):
    """
    Release correction results for a single theme.

    After release, students who submitted essays for this theme
    can view their competency scores.
    """
    return ThemeService(db).release_results(theme_id, current_user.id)


@router.get(
    '/{theme_id}/results-released',
    response_model=dict,
)
def check_results_released(theme_id: UUID, db: Session = Depends(get_db)):
    """
    Check whether correction results have been released for a theme.

    Returns { "released": true/false }.
    """
    released = ThemeService(db).check_results_released(theme_id)
    return {'released': released}
