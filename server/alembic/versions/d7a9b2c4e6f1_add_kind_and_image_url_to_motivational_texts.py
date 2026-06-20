"""add kind and image_url to motivational_texts

Revision ID: d7a9b2c4e6f1
Revises: b3c4d5e6f7a8
Create Date: 2026-06-14 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = 'd7a9b2c4e6f1'
down_revision: str | Sequence[str] | None = 'b3c4d5e6f7a8'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

motivational_text_kind = sa.Enum('TEXT', 'IMAGE', name='motivationaltextkind')


def upgrade() -> None:
    """Add kind and image_url columns to motivational_texts table."""
    bind = op.get_bind()
    motivational_text_kind.create(bind, checkfirst=True)
    op.add_column(
        'motivational_texts',
        sa.Column(
            'kind',
            motivational_text_kind,
            nullable=False,
            server_default='TEXT',
        ),
    )
    op.add_column(
        'motivational_texts',
        sa.Column('image_url', sa.String(500), nullable=True),
    )


def downgrade() -> None:
    """Remove kind and image_url columns from motivational_texts table."""
    op.drop_column('motivational_texts', 'image_url')
    op.drop_column('motivational_texts', 'kind')
    motivational_text_kind.drop(op.get_bind(), checkfirst=True)
