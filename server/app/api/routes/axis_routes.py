from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.core.deps import get_current_teacher_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.theme_schema import AxisCreate, AxisResponse
from app.services.axis_service import AxisService

router = APIRouter(prefix='/axes', tags=['axes'])


@router.post('/', response_model=AxisResponse, status_code=http_status.HTTP_201_CREATED)
def create_axis(
    payload: AxisCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    """Create a new knowledge axis (e.g. 'Tecnologia e Inovação')."""
    return AxisService(db).create_axis(payload)


@router.get('/', response_model=list[AxisResponse])
def get_axes(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    """List all available axes ordered alphabetically."""
    return AxisService(db).get_axes()


@router.get('/{axis_id}', response_model=AxisResponse)
def get_axis(
    axis_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    """Retrieve a single axis by UUID."""
    return AxisService(db).get_axis(axis_id)


@router.patch('/{axis_id}', response_model=AxisResponse)
def update_axis(
    axis_id: UUID,
    payload: AxisCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    """Update an axis title by UUID."""
    return AxisService(db).update_axis(axis_id, payload)


@router.delete('/{axis_id}', status_code=http_status.HTTP_204_NO_CONTENT)
def delete_axis(
    axis_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_teacher_user),
):
    """Delete an axis by UUID."""
    AxisService(db).delete_axis(axis_id)
