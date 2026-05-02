"""add theme interval, week number and active status

Revision ID: b7e4a1c9d2f0
Revises: f6c1d2e3a4b5
Create Date: 2026-04-28 15:30:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = 'b7e4a1c9d2f0'
down_revision: str | Sequence[str] | None = 'f6c1d2e3a4b5'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('themes', sa.Column('week_number', sa.Integer(), nullable=True))
    op.add_column('themes', sa.Column('release_date', sa.Date(), nullable=True))
    op.add_column('themes', sa.Column('due_date', sa.Date(), nullable=True))
    op.add_column(
        'themes',
        sa.Column(
            'is_active',
            sa.Boolean(),
            nullable=False,
            server_default=sa.text('true'),
        ),
    )
    op.add_column(
        'themes',
        sa.Column(
            'updated_at',
            postgresql.TIMESTAMP(timezone=True),
            nullable=True,
            server_default=sa.text('now()'),
        ),
    )

    op.execute(
        """
        UPDATE themes
        SET
            release_date = COALESCE(reference_week, created_at::date),
            due_date = COALESCE(reference_week, created_at::date),
            week_number = 1,
            is_active = COALESCE(is_active, true),
            updated_at = COALESCE(updated_at, created_at, now())
        """
    )

    op.alter_column('themes', 'week_number', nullable=False)
    op.alter_column('themes', 'release_date', nullable=False)
    op.alter_column('themes', 'due_date', nullable=False)
    op.alter_column('themes', 'updated_at', nullable=False)

    op.create_check_constraint(
        'ck_themes_week_number_positive', 'themes', 'week_number >= 1'
    )
    op.create_check_constraint(
        'ck_themes_release_before_due',
        'themes',
        'release_date <= due_date',
    )

    op.create_index('ix_themes_is_active', 'themes', ['is_active'], unique=False)
    op.create_index('ix_themes_week_number', 'themes', ['week_number'], unique=False)
    op.create_index('ix_themes_release_date', 'themes', ['release_date'], unique=False)
    op.create_index('ix_themes_due_date', 'themes', ['due_date'], unique=False)

    op.drop_column('themes', 'reference_week')


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column('themes', sa.Column('reference_week', sa.Date(), nullable=True))
    op.execute('UPDATE themes SET reference_week = release_date')

    op.drop_index('ix_themes_due_date', table_name='themes')
    op.drop_index('ix_themes_release_date', table_name='themes')
    op.drop_index('ix_themes_week_number', table_name='themes')
    op.drop_index('ix_themes_is_active', table_name='themes')

    op.drop_constraint('ck_themes_release_before_due', 'themes', type_='check')
    op.drop_constraint('ck_themes_week_number_positive', 'themes', type_='check')

    op.drop_column('themes', 'updated_at')
    op.drop_column('themes', 'is_active')
    op.drop_column('themes', 'due_date')
    op.drop_column('themes', 'release_date')
    op.drop_column('themes', 'week_number')
