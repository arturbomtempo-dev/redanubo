from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_staff_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.model_config_schema import (
    AIModelSettingResponse,
    AIModelSettingUpdateRequest,
)
from app.services.model_config_service import ModelConfigService

router = APIRouter(prefix='/config/modelo-ia', tags=['model-config'])


@router.get('/', response_model=AIModelSettingResponse)
def get_current_ai_model(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    """Get current global AI model setting."""
    return ModelConfigService(db).get_current_model()


@router.patch('/', response_model=AIModelSettingResponse)
def update_current_ai_model(
    payload: AIModelSettingUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user),
):
    """Update global AI model setting."""
    return ModelConfigService(db).update_current_model(payload.model_name, current_user)
