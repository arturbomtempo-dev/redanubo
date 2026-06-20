"""add ai model pricing and token usage tables

Revision ID: e8c1f2a4b7d3
Revises: d7a9b2c4e6f1
Create Date: 2026-06-16 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = 'e8c1f2a4b7d3'
down_revision: str | Sequence[str] | None = 'd7a9b2c4e6f1'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'ai_model_pricing',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('model_name', sa.VARCHAR(length=80), nullable=False),
        sa.Column(
            'input_price_per_million_tokens', sa.Numeric(12, 6), nullable=False
        ),
        sa.Column(
            'output_price_per_million_tokens', sa.Numeric(12, 6), nullable=False
        ),
        sa.Column('updated_by_user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            'created_at',
            postgresql.TIMESTAMP(timezone=True),
            server_default=sa.text('now()'),
            nullable=False,
        ),
        sa.Column(
            'updated_at',
            postgresql.TIMESTAMP(timezone=True),
            server_default=sa.text('now()'),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(['updated_by_user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('model_name', name='uq_ai_model_pricing_model_name'),
        sa.CheckConstraint(
            'input_price_per_million_tokens >= 0',
            name='ck_ai_model_pricing_input_non_negative',
        ),
        sa.CheckConstraint(
            'output_price_per_million_tokens >= 0',
            name='ck_ai_model_pricing_output_non_negative',
        ),
    )
    op.create_index(
        'ix_ai_model_pricing_model_name',
        'ai_model_pricing',
        ['model_name'],
    )

    op.create_table(
        'ai_token_usage',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('essay_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('competency_code', sa.VARCHAR(length=16), nullable=True),
        sa.Column('model_name', sa.VARCHAR(length=80), nullable=False),
        sa.Column('input_tokens', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('output_tokens', sa.Integer(), nullable=False, server_default='0'),
        sa.Column(
            'created_at',
            postgresql.TIMESTAMP(timezone=True),
            server_default=sa.text('now()'),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(['essay_id'], ['essays.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.CheckConstraint(
            'input_tokens >= 0', name='ck_ai_token_usage_input_non_negative'
        ),
        sa.CheckConstraint(
            'output_tokens >= 0', name='ck_ai_token_usage_output_non_negative'
        ),
    )
    op.create_index(
        'ix_ai_token_usage_model_name', 'ai_token_usage', ['model_name']
    )
    op.create_index('ix_ai_token_usage_essay_id', 'ai_token_usage', ['essay_id'])
    op.create_index(
        'ix_ai_token_usage_created_at', 'ai_token_usage', ['created_at']
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_ai_token_usage_created_at', table_name='ai_token_usage')
    op.drop_index('ix_ai_token_usage_essay_id', table_name='ai_token_usage')
    op.drop_index('ix_ai_token_usage_model_name', table_name='ai_token_usage')
    op.drop_table('ai_token_usage')

    op.drop_index('ix_ai_model_pricing_model_name', table_name='ai_model_pricing')
    op.drop_table('ai_model_pricing')
