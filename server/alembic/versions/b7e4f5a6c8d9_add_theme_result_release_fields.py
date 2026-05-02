"""add theme result release fields

Revision ID: b7e4f5a6c8d9
Revises: f6c1d2e3a4b5
Create Date: 2026-04-28 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = 'b7e4f5a6c8d9'
down_revision: str | Sequence[str] | None = 'f6c1d2e3a4b5'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        'themes',
        sa.Column(
            'results_released_at',
            postgresql.TIMESTAMP(timezone=True),
            nullable=True,
        ),
    )
    op.add_column(
        'themes',
        sa.Column(
            'released_by_user_id',
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey('users.id'),
            nullable=True,
        ),
    )


def downgrade() -> None:
    op.drop_column('themes', 'released_by_user_id')
    op.drop_column('themes', 'results_released_at')
