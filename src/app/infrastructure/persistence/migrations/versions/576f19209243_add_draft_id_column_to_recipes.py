"""add draft_id column to recipes

Revision ID: 576f19209243
Revises: 2a32ba6cc00f
Create Date: 2026-12-22 19:47:16.549073

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '576f19209243'
down_revision: Union[str, Sequence[str], None] = '2a32ba6cc00f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("recipes") as batch_op:
        batch_op.add_column(sa.Column("draft_id", sa.String(length=36), nullable=True))
        batch_op.create_foreign_key(
            "fk_recipes_draft_id_drafts",
            "drafts",
            ["draft_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("recipes") as batch_op:
        batch_op.drop_constraint("fk_recipes_draft_id_drafts", type_="foreignkey")
        batch_op.drop_column("draft_id")
