from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_staff_user
from app.db.dependencies import get_db
from app.models.enums import CompetencyCode
from app.models.user import User
from app.schemas.prompt_schema import (
    PromptCreateRequest,
    PromptDeleteResponse,
    PromptHistoryResponse,
    PromptVersionResponse,
)
from app.services.prompt_service import PromptService

router = APIRouter(prefix='/prompts', tags=['prompts'])


@router.get('/', response_model=list[PromptVersionResponse])
def list_active_prompts(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    """List active prompt version for each competency."""
    return PromptService(db).list_active_prompts()


@router.get('/{competency_code}', response_model=PromptHistoryResponse)
def get_prompt_history(
    competency_code: CompetencyCode,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    """List paginated prompt history for one competency."""
    return PromptService(db).get_history(competency_code, page, page_size)


@router.post('/{competency_code}', response_model=PromptVersionResponse)
def create_prompt_version(
    competency_code: CompetencyCode,
    payload: PromptCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user),
):
    """Create a new active prompt version and deactivate current active."""
    return PromptService(db).create_new_version(
        competency_code,
        payload.title,
        payload.content,
        current_user,
    )


@router.patch('/{prompt_id}/downgrade', response_model=PromptVersionResponse)
def downgrade_prompt_version(
    prompt_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    """Activate a previous prompt version and deactivate the current active one."""
    return PromptService(db).downgrade_version(prompt_id)


@router.delete('/{prompt_id}', response_model=PromptDeleteResponse)
def delete_prompt_version(
    prompt_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    """Delete an inactive prompt version."""
    PromptService(db).delete_version(prompt_id)
    return PromptDeleteResponse(detail='Prompt version deleted successfully')
