import logging
import uuid
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.ai_model_pricing import AIModelPricing
from app.models.ai_token_usage import AITokenUsage
from app.models.user import User
from app.repositories.model_pricing_repository import ModelPricingRepository
from app.repositories.token_usage_repository import TokenUsageRepository
from app.schemas.model_pricing_schema import (
    ModelCostEstimateResponse,
    ModelPricingResponse,
    ModelPricingUpsertRequest,
)

logger = logging.getLogger(__name__)


class ModelPricingService:
    """Service layer for per-model pricing and cost estimates."""

    def __init__(self, db: Session):
        self.db = db
        self.pricing_repository = ModelPricingRepository(db)
        self.usage_repository = TokenUsageRepository(db)

    def list_pricing(self) -> list[ModelPricingResponse]:
        rows = self.pricing_repository.list_all()
        return [ModelPricingResponse.model_validate(row) for row in rows]

    def upsert_pricing(
        self,
        model_name: str,
        payload: ModelPricingUpsertRequest,
        current_user: User,
    ) -> ModelPricingResponse:
        existing = self.pricing_repository.get_by_model_name(model_name)
        input_price = Decimal(str(payload.input_price_per_million_tokens))
        output_price = Decimal(str(payload.output_price_per_million_tokens))

        if existing is None:
            pricing = AIModelPricing(
                id=uuid.uuid4(),
                model_name=model_name,
                input_price_per_million_tokens=input_price,
                output_price_per_million_tokens=output_price,
                updated_by_user_id=current_user.id,
            )
            pricing = self.pricing_repository.add(pricing)
        else:
            existing.input_price_per_million_tokens = input_price
            existing.output_price_per_million_tokens = output_price
            existing.updated_by_user_id = current_user.id
            existing.updated_at = datetime.now(UTC)
            pricing = existing

        pricing = self.pricing_repository.commit_and_refresh(pricing)
        return ModelPricingResponse.model_validate(pricing)

    def record_token_usage(
        self,
        model_name: str,
        competency_code: str | None,
        input_tokens: int | None,
        output_tokens: int | None,
        essay_id=None,
    ) -> None:
        """Persist one telemetry row. Best-effort: any error is logged and swallowed."""
        if not model_name:
            return
        if input_tokens is None and output_tokens is None:
            return

        try:
            usage = AITokenUsage(
                id=uuid.uuid4(),
                essay_id=essay_id,
                competency_code=competency_code,
                model_name=model_name,
                input_tokens=max(int(input_tokens or 0), 0),
                output_tokens=max(int(output_tokens or 0), 0),
            )
            self.usage_repository.add(usage)
            self.db.commit()
        except Exception as exc:  # noqa: BLE001 - telemetry must never abort correction
            logger.warning('Failed to persist token usage for %s: %s', model_name, exc)
            self.db.rollback()

    def compute_estimate(self, model_name: str) -> ModelCostEstimateResponse:
        pricing = self.pricing_repository.get_by_model_name(model_name)
        avg_input, avg_output, sample_size = (
            self.usage_repository.average_tokens_for_model(
                model_name, settings.cost_estimate_window_size
            )
        )

        has_pricing = pricing is not None
        has_data = sample_size > 0
        estimated_cost_brl: float | None = None

        has_tokens = avg_input is not None and avg_output is not None
        if has_pricing and has_data and has_tokens:
            input_price = float(pricing.input_price_per_million_tokens)
            output_price = float(pricing.output_price_per_million_tokens)
            usd_cost = (
                avg_input * input_price + avg_output * output_price
            ) / 1_000_000.0
            estimated_cost_brl = round(usd_cost * settings.usd_to_brl, 4)

        return ModelCostEstimateResponse(
            model_name=model_name,
            avg_input_tokens=avg_input,
            avg_output_tokens=avg_output,
            estimated_cost_brl=estimated_cost_brl,
            sample_size=sample_size,
            has_data=has_data,
            has_pricing=has_pricing,
        )
