import uuid
from uuid import UUID

from sqlalchemy.orm import Session

from app.exceptions.base import ConflictError, NotFoundError
from app.models.axis import Axis
from app.repositories.axis_repository import AxisRepository
from app.schemas.theme_schema import AxisCreate, AxisResponse


class AxisService:
    """Service for axis business logic."""

    def __init__(self, db: Session):
        self.repository = AxisRepository(db)

    def create_axis(self, data: AxisCreate) -> AxisResponse:
        if self.repository.get_by_title(data.title):
            raise ConflictError('Já existe um eixo temático com este nome.')
        axis = Axis(id=uuid.uuid4(), title=data.title)
        created = self.repository.create(axis)
        return AxisResponse(id=created.id, title=created.title, theme_count=0)

    def get_axis(self, axis_id: UUID) -> AxisResponse:
        row = self.repository.get_by_id(axis_id)
        if not row:
            raise NotFoundError('Axis not found')
        axis, count = row
        return AxisResponse(id=axis.id, title=axis.title, theme_count=count)

    def get_axes(self) -> list[AxisResponse]:
        return [
            AxisResponse(id=axis.id, title=axis.title, theme_count=count)
            for axis, count in self.repository.get_all()
        ]

    def update_axis(self, axis_id: UUID, data: AxisCreate) -> AxisResponse:
        axis = self.repository.get_axis_only(axis_id)
        if not axis:
            raise NotFoundError('Axis not found')
        if self.repository.get_by_title(data.title, exclude_id=axis_id):
            raise ConflictError('Já existe um eixo temático com este nome.')
        axis.title = data.title
        updated = self.repository.update(axis)
        row = self.repository.get_by_id(updated.id)
        axis_obj, count = row
        return AxisResponse(id=axis_obj.id, title=axis_obj.title, theme_count=count)

    def delete_axis(self, axis_id: UUID) -> None:
        axis = self.repository.get_axis_only(axis_id)
        if not axis:
            raise NotFoundError('Axis not found')
        self.repository.delete(axis)
