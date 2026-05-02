"""add essay results_released_at

Revision ID: c8d9e0f1a2b3
Revises: b7e4f5a6c8d9
Create Date: 2026-04-29 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = 'c8d9e0f1a2b3'
down_revision: str | Sequence[str] | None = 'b7e4f5a6c8d9'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        'essays',
        sa.Column(
            'results_released_at',
            postgresql.TIMESTAMP(timezone=True),
            nullable=True,
        ),
    )


def downgrade() -> None:
    op.drop_column('essays', 'results_released_at')
