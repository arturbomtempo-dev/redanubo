from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.axis import Axis
from app.models.theme import ThemeAxis


class AxisRepository:
    """Repository for Axis database operations."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, axis_id: UUID) -> tuple[Axis, int] | None:
        row = (
            self.db.query(Axis, func.count(ThemeAxis.theme_id).label('theme_count'))
            .outerjoin(ThemeAxis, ThemeAxis.axis_id == Axis.id)
            .filter(Axis.id == axis_id)
            .group_by(Axis.id)
            .first()
        )
        return row

    def get_all(self) -> list[tuple[Axis, int]]:
        return (
            self.db.query(Axis, func.count(ThemeAxis.theme_id).label('theme_count'))
            .outerjoin(ThemeAxis, ThemeAxis.axis_id == Axis.id)
            .group_by(Axis.id)
            .order_by(Axis.title)
            .all()
        )

    def create(self, axis: Axis) -> Axis:
        self.db.add(axis)
        self.db.commit()
        self.db.refresh(axis)
        return axis

    def update(self, axis: Axis) -> Axis:
        self.db.commit()
        self.db.refresh(axis)
        return axis

    def delete(self, axis: Axis) -> None:
        self.db.delete(axis)
        self.db.commit()

    def get_axis_only(self, axis_id: UUID) -> Axis | None:
        return self.db.query(Axis).filter(Axis.id == axis_id).first()

    def get_by_title(self, title: str, exclude_id: UUID | None = None) -> Axis | None:
        query = self.db.query(Axis).filter(func.lower(Axis.title) == func.lower(title))
        if exclude_id is not None:
            query = query.filter(Axis.id != exclude_id)
        return query.first()
