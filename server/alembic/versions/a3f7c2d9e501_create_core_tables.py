"""create core tables

Revision ID: a3f7c2d9e501
Revises: 18a31d8b4a6b
Create Date: 2026-03-24 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = 'a3f7c2d9e501'
down_revision: str | Sequence[str] | None = '18a31d8b4a6b'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    competencycode_enum = postgresql.ENUM(
        'C1', 'C2', 'C3', 'C4', 'C5', name='competencycode', create_type=False
    )
    competencycode_enum.create(op.get_bind(), checkfirst=True)

    essaystatus_enum = postgresql.ENUM(
        'SUBMITTED', 'UNDER_REVIEW', 'CORRECTED', name='essaystatus', create_type=False
    )
    essaystatus_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        'axes',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.VARCHAR(length=200), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )

    op.create_table(
        'themes',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.VARCHAR(length=300), nullable=False),
        sa.Column('reference_week', sa.DATE(), nullable=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            'created_at',
            postgresql.TIMESTAMP(timezone=True),
            server_default=sa.text('now()'),
            nullable=True,
        ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
    )

    op.create_table(
        'theme_axes',
        sa.Column('theme_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('axis_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(['axis_id'], ['axes.id']),
        sa.ForeignKeyConstraint(['theme_id'], ['themes.id']),
        sa.PrimaryKeyConstraint('theme_id', 'axis_id'),
    )

    op.create_table(
        'motivational_texts',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('theme_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.VARCHAR(length=300), nullable=True),
        sa.Column('content', sa.VARCHAR(length=5000), nullable=False),
        sa.ForeignKeyConstraint(['theme_id'], ['themes.id']),
        sa.PrimaryKeyConstraint('id'),
    )

    op.create_table(
        'essays',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('theme_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('photo_url', sa.VARCHAR(length=500), nullable=True),
        sa.Column('transcription', sa.TEXT(), nullable=True),
        sa.Column(
            'status',
            postgresql.ENUM(
                'SUBMITTED',
                'UNDER_REVIEW',
                'CORRECTED',
                name='essaystatus',
                create_type=False,
            ),
            nullable=False,
            server_default='SUBMITTED',
        ),
        sa.Column(
            'submitted_at',
            postgresql.TIMESTAMP(timezone=True),
            server_default=sa.text('now()'),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(['theme_id'], ['themes.id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
    )

    op.create_table(
        'essay_corrections',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('essay_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('total_score', sa.INTEGER(), nullable=True),
        sa.Column('feedback', sa.TEXT(), nullable=True),
        sa.Column(
            'corrected_at',
            postgresql.TIMESTAMP(timezone=True),
            server_default=sa.text('now()'),
            nullable=True,
        ),
        sa.ForeignKeyConstraint(['essay_id'], ['essays.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('essay_id'),
    )

    op.create_table(
        'competency_scores',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('correction_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('competency_code', sa.VARCHAR(length=2), nullable=False),
        sa.Column('score', sa.INTEGER(), nullable=True),
        sa.Column('comment', sa.TEXT(), nullable=True),
        sa.ForeignKeyConstraint(['correction_id'], ['essay_corrections.id']),
        sa.PrimaryKeyConstraint('id'),
    )

    op.create_table(
        'prompts',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            'competency_code',
            postgresql.ENUM(
                'C1',
                'C2',
                'C3',
                'C4',
                'C5',
                name='competencycode',
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column('title', sa.VARCHAR(length=150), nullable=False),
        sa.Column('content', sa.TEXT(), nullable=False),
        sa.Column('version', sa.INTEGER(), nullable=True),
        sa.Column('is_active', sa.BOOLEAN(), nullable=True),
        sa.Column(
            'created_at',
            postgresql.TIMESTAMP(timezone=True),
            server_default=sa.text('now()'),
            nullable=True,
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        op.f('ix_prompts_competency_code'), 'prompts', ['competency_code'], unique=False
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_prompts_competency_code'), table_name='prompts')
    op.drop_table('prompts')
    op.drop_table('competency_scores')
    op.drop_table('essay_corrections')
    op.drop_table('essays')
    op.drop_table('motivational_texts')
    op.drop_table('theme_axes')
    op.drop_table('themes')
    op.drop_table('axes')

    sa.Enum('SUBMITTED', 'UNDER_REVIEW', 'CORRECTED', name='essaystatus').drop(
        op.get_bind(), checkfirst=True
    )
    sa.Enum('C1', 'C2', 'C3', 'C4', 'C5', name='competencycode').drop(
        op.get_bind(), checkfirst=True
    )
