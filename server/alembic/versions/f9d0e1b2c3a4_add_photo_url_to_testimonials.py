from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = 'f9d0e1b2c3a4'
down_revision: str | Sequence[str] | None = 'e8c1f2a4b7d3'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        'testimonials', sa.Column('photo_url', sa.String(length=2048), nullable=True)
    )


def downgrade() -> None:
    op.drop_column('testimonials', 'photo_url')
