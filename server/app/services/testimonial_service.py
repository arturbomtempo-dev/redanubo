from uuid import UUID

from sqlalchemy.orm import Session

from app.exceptions.base import NotFoundError
from app.models.testimonial import Testimonial
from app.repositories.testimonial_repository import TestimonialRepository
from app.schemas.testimonial_schema import TestimonialCreate


class TestimonialService:
    def __init__(self, db: Session):
        self.repo = TestimonialRepository(db)

    def get_my_testimonial(self, user_id: UUID) -> Testimonial | None:
        return self.repo.get_by_user_id(user_id)

    def get_all(self) -> list[Testimonial]:
        return self.repo.get_all()

    def upsert(self, user_id: UUID, data: TestimonialCreate) -> Testimonial:
        existing = self.repo.get_by_user_id(user_id)

        if existing:
            existing.content = data.content
            existing.university = data.university
            existing.course = data.course
            existing.photo_url = data.photo_url
            return self.repo.update(existing)

        testimonial = Testimonial(
            user_id=user_id,
            content=data.content,
            university=data.university,
            course=data.course,
            photo_url=data.photo_url,
        )
        return self.repo.create(testimonial)

    def delete_my_testimonial(self, user_id: UUID) -> None:
        testimonial = self.repo.get_by_user_id(user_id)
        if not testimonial:
            raise NotFoundError('Testimonial not found')
        self.repo.delete(testimonial)
