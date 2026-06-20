from fastapi import APIRouter, Depends
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.core.deps import get_current_alumni_user, get_current_staff_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.testimonial_schema import TestimonialCreate, TestimonialResponse
from app.services.testimonial_service import TestimonialService

router = APIRouter(prefix='/testimonials', tags=['testimonials'])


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
