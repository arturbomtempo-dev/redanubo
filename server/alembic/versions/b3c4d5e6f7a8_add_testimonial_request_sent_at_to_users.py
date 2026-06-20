"""add testimonial_request_sent_at to users

Revision ID: b3c4d5e6f7a8
Revises: a2c4e6f8b1d3
Create Date: 2026-05-28 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = 'b3c4d5e6f7a8'
down_revision: str | Sequence[str] | None = 'a2c4e6f8b1d3'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add testimonial_request_sent_at column to users table."""
    op.add_column(
        'users',
        sa.Column(
            'testimonial_request_sent_at',
            postgresql.TIMESTAMP(timezone=True),
            nullable=True,
        ),
    )


def downgrade() -> None:
    """Remove testimonial_request_sent_at column from users table."""
    op.drop_column('users', 'testimonial_request_sent_at')
