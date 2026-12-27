"""initial empty revision

Revision ID: 4dd9c0edcee5
Revises:
Create Date: 2026-12-27 17:53:29.850807

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "4dd9c0edcee5"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
