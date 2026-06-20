import math
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

_MAX_PRICE_PER_MILLION = 10_000.0

_PRICE_FIELDS = ('input_price_per_million_tokens', 'output_price_per_million_tokens')


class ModelPricingUpsertRequest(BaseModel):
    """Payload accepted by PUT /config/precos-modelos/{model_name}."""

    model_config = ConfigDict(extra='forbid')

    input_price_per_million_tokens: float = Field(
        ..., ge=0, le=_MAX_PRICE_PER_MILLION
    )
    output_price_per_million_tokens: float = Field(
        ..., ge=0, le=_MAX_PRICE_PER_MILLION
    )

    @field_validator(*_PRICE_FIELDS)
    @classmethod
    def reject_non_finite(cls, value: float) -> float:
        if not math.isfinite(value):
            raise ValueError('Price must be a finite number')
        return value


class ModelPricingResponse(BaseModel):
    """Pricing record returned to the staff UI."""

    model_config = ConfigDict(extra='forbid', from_attributes=True)

    id: UUID
    model_name: str
    input_price_per_million_tokens: Decimal
    output_price_per_million_tokens: Decimal
    updated_by_user_id: UUID | None
    updated_at: datetime


class ModelCostEstimateResponse(BaseModel):
    """Estimated cost-per-essay for a model based on recent token usage."""

    model_config = ConfigDict(extra='forbid')

    model_name: str
    avg_input_tokens: float | None
    avg_output_tokens: float | None
    estimated_cost_brl: float | None
    sample_size: int
    has_data: bool
    has_pricing: bool
