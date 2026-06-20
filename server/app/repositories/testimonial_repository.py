from uuid import UUID

from sqlalchemy.orm import Session

from app.models.testimonial import Testimonial


class TestimonialRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_user_id(self, user_id: UUID) -> Testimonial | None:
        return self.db.query(Testimonial).filter(Testimonial.user_id == user_id).first()

    def create(self, testimonial: Testimonial) -> Testimonial:
        self.db.add(testimonial)
        self.db.commit()
        self.db.refresh(testimonial)
        return testimonial

    def update(self, testimonial: Testimonial) -> Testimonial:
        self.db.commit()
        self.db.refresh(testimonial)
        return testimonial

    def delete(self, testimonial: Testimonial) -> None:
        self.db.delete(testimonial)
        self.db.commit()

    def get_all(self) -> list[Testimonial]:
        return self.db.query(Testimonial).all()
