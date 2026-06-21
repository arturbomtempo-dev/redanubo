from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.core.cloudinary import upload_image
from app.core.deps import get_current_alumni_user, get_current_staff_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.testimonial_schema import TestimonialCreate, TestimonialResponse
from app.services.testimonial_service import TestimonialService

router = APIRouter(prefix='/testimonials', tags=['testimonials'])

ALLOWED_PHOTO_CONTENT_TYPES = {'image/jpeg', 'image/png', 'image/webp'}


@router.post('/photo', status_code=http_status.HTTP_201_CREATED)
def upload_testimonial_photo(
    photo: UploadFile = File(...),
    _: User = Depends(get_current_alumni_user),
):
    """Upload a profile photo for a testimonial to Cloudinary.

    Returns the hosted image URL, which the client then sends back inside the
    testimonial payload as ``photo_url``.
    """
    if photo.content_type not in ALLOWED_PHOTO_CONTENT_TYPES:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail='O arquivo deve ser uma imagem JPEG, PNG ou WebP.',
        )
    return {'photo_url': upload_image(photo)}


@router.get('', response_model=list[TestimonialResponse])
def list_all_testimonials(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    """Return all submitted testimonials. Staff only."""
    service = TestimonialService(db)
    return service.get_all()


@router.get('/me', response_model=TestimonialResponse | None)
def get_my_testimonial(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_alumni_user),
):
    """Return the authenticated alumni's testimonial, or null if none exists."""
    service = TestimonialService(db)
    return service.get_my_testimonial(current_user.id)


@router.post('', response_model=TestimonialResponse)
def upsert_testimonial(
    data: TestimonialCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_alumni_user),
):
    """Create or update the authenticated alumni's testimonial (upsert).

    If no testimonial exists for this user, one is created. If one already
    exists, it is updated in place. Each alumni can have only one testimonial.
    """
    service = TestimonialService(db)
    return service.upsert(current_user.id, data)


@router.delete('/me', status_code=http_status.HTTP_204_NO_CONTENT)
def delete_my_testimonial(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_alumni_user),
):
    """Permanently delete the authenticated alumni's testimonial."""
    service = TestimonialService(db)
    service.delete_my_testimonial(current_user.id)
