from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = 'c9e2f3a4b5d6'
down_revision: str | Sequence[str] | None = 'b7e4a1c9d2f0'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        'themes',
        sa.Column('video_url', sa.String(2048), nullable=True),
    )


def downgrade() -> None:
    op.drop_column('themes', 'video_url')
