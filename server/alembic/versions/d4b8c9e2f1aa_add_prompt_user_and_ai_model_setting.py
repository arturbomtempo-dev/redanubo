"""add prompt user and ai model setting

Revision ID: d4b8c9e2f1aa
Revises: a3f7c2d9e501
Create Date: 2026-04-15 21:00:00.000000

"""

import uuid
from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = 'd4b8c9e2f1aa'
down_revision: str | Sequence[str] | None = 'a3f7c2d9e501'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'prompts', sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.create_foreign_key(
        'fk_prompts_user_id_users', 'prompts', 'users', ['user_id'], ['id']
    )

    op.create_unique_constraint(
        'uq_prompts_competency_version', 'prompts', ['competency_code', 'version']
    )
    op.create_index(
        'uq_prompts_active_by_competency',
        'prompts',
        ['competency_code'],
        unique=True,
        postgresql_where=sa.text('is_active = true'),
    )

    op.create_table(
        'ai_model_settings',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('model_name', sa.VARCHAR(length=50), nullable=False),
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
    )

    ai_model_settings_table = sa.table(
        'ai_model_settings',
        sa.column('id', postgresql.UUID(as_uuid=True)),
        sa.column('model_name', sa.VARCHAR(length=50)),
    )
    op.bulk_insert(
        ai_model_settings_table,
        [{'id': uuid.uuid4(), 'model_name': 'gemini-2.5-flash'}],
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('ai_model_settings')

    op.drop_index('uq_prompts_active_by_competency', table_name='prompts')
    op.drop_constraint('uq_prompts_competency_version', 'prompts', type_='unique')

    op.drop_constraint('fk_prompts_user_id_users', 'prompts', type_='foreignkey')
    op.drop_column('prompts', 'user_id')
