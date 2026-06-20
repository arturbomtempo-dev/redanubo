from sqlalchemy.orm import Session

from app.models.ai_model_pricing import AIModelPricing


class ModelPricingRepository:
    """Repository for per-model pricing rows."""

    def __init__(self, db: Session):
        self.db = db

    def list_all(self) -> list[AIModelPricing]:
        return (
            self.db.query(AIModelPricing)
            .order_by(AIModelPricing.model_name.asc())
            .all()
        )

    def get_by_model_name(self, model_name: str) -> AIModelPricing | None:
        return (
            self.db.query(AIModelPricing)
            .filter(AIModelPricing.model_name == model_name)
            .one_or_none()
        )

    def add(self, pricing: AIModelPricing) -> AIModelPricing:
        self.db.add(pricing)
        self.db.flush()
        return pricing

    def commit_and_refresh(self, pricing: AIModelPricing) -> AIModelPricing:
        self.db.commit()
        self.db.refresh(pricing)
        return pricing
