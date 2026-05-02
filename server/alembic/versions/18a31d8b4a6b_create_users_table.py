"""create users table

Revision ID: 18a31d8b4a6b
Revises:
Create Date: 2026-03-19 01:02:30.885594

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = '18a31d8b4a6b'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.VARCHAR(length=150), nullable=False),
        sa.Column('email', sa.VARCHAR(length=150), nullable=False),
        sa.Column('password', sa.VARCHAR(length=255), nullable=False),
        sa.Column('cpf', sa.VARCHAR(length=14), nullable=True),
        sa.Column('phone', sa.VARCHAR(length=20), nullable=True),
        sa.Column('birth_date', sa.DATE(), nullable=True),
        sa.Column(
            'role',
            postgresql.ENUM('STUDENT', 'TEACHER', 'STAFF', 'ALUMNI', name='userrole'),
            nullable=False,
        ),
        sa.Column(
            'status',
            postgresql.ENUM(
                'ACTIVE', 'INACTIVE', 'PENDING_APPROVAL', name='userstatus'
            ),
            nullable=False,
            server_default='PENDING_APPROVAL',
        ),
        sa.Column('profile_image', sa.VARCHAR(length=500), nullable=True),
        sa.Column(
            'created_at',
            postgresql.TIMESTAMP(timezone=True),
            server_default=sa.text('now()'),
            nullable=True,
        ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
    sa.Enum('ACTIVE', 'INACTIVE', 'PENDING_APPROVAL', name='userstatus').drop(
        op.get_bind(), checkfirst=True
    )
    sa.Enum('STUDENT', 'TEACHER', 'STAFF', 'ALUMNI', name='userrole').drop(
        op.get_bind(), checkfirst=True
    )
