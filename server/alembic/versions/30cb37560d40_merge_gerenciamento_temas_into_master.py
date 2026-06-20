"""merge_gerenciamento_temas_into_master

Revision ID: 30cb37560d40
Revises: c9e2f3a4b5d6, e5f6a7b8c9d0
Create Date: 2026-04-29 23:33:56.683075

"""

from collections.abc import Sequence

revision: str = '30cb37560d40'
down_revision: str | Sequence[str] | None = ('c9e2f3a4b5d6', 'e5f6a7b8c9d0')
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
