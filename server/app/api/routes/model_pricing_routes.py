from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_staff_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.model_pricing_schema import (
    ModelCostEstimateResponse,
    ModelPricingResponse,
    ModelPricingUpsertRequest,
)
from app.services.model_pricing_service import ModelPricingService

router = APIRouter(prefix='/config/precos-modelos', tags=['model-pricing'])


@router.get('/', response_model=list[ModelPricingResponse])
def list_model_pricing(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    """List per-token pricing configured for each AI model."""
    return ModelPricingService(db).list_pricing()


@router.put('/{model_name}', response_model=ModelPricingResponse)
def upsert_model_pricing(
    model_name: str,
    payload: ModelPricingUpsertRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user),
):
    """Create or update per-token pricing for a given AI model."""
    return ModelPricingService(db).upsert_pricing(model_name, payload, current_user)


@router.get('/estimativa/{model_name}', response_model=ModelCostEstimateResponse)
def estimate_model_cost(
    model_name: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_staff_user),
):
    """Estimate per-essay cost (BRL) from real token usage and configured pricing."""
    return ModelPricingService(db).compute_estimate(model_name)
