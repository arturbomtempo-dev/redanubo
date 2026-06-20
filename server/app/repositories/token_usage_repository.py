from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.models.ai_token_usage import AITokenUsage


class TokenUsageRepository:
    """Repository for AI token-usage telemetry."""

    def __init__(self, db: Session):
        self.db = db

    def add(self, usage: AITokenUsage) -> AITokenUsage:
        self.db.add(usage)
        self.db.flush()
        return usage

    def average_tokens_for_model(
        self, model_name: str, sample_size: int
    ) -> tuple[float | None, float | None, int]:
        """Return (avg_input, avg_output, sample_size_actual) for the latest N rows."""
        subquery = (
            self.db.query(
                AITokenUsage.input_tokens,
                AITokenUsage.output_tokens,
            )
            .filter(AITokenUsage.model_name == model_name)
            .order_by(desc(AITokenUsage.created_at))
            .limit(sample_size)
            .subquery()
        )

        row = self.db.query(
            func.avg(subquery.c.input_tokens),
            func.avg(subquery.c.output_tokens),
            func.count(subquery.c.input_tokens),
        ).one()

        avg_input, avg_output, count = row
        if count == 0:
            return None, None, 0
        return float(avg_input), float(avg_output), int(count)
