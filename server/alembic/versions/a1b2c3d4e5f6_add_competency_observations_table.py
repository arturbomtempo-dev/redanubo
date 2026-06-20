"""add competency_observations table

Revision ID: a1b2c3d4e5f6
Revises: 30cb37560d40
Create Date: 2026-05-01 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = 'a1b2c3d4e5f6'
down_revision: str | Sequence[str] | None = '30cb37560d40'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        'competency_observations',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('competency_score_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('order_index', sa.Integer(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(
            ['competency_score_id'],
            ['competency_scores.id'],
            ondelete='CASCADE',
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'ix_competency_observations_score_id',
        'competency_observations',
        ['competency_score_id'],
    )


def downgrade() -> None:
    op.drop_index(
        'ix_competency_observations_score_id', table_name='competency_observations'
    )
    op.drop_table('competency_observations')
