"""datasets_set_null_on_delete

Revision ID: dbf06aed02d5
Revises: 576f19209243
Create Date: 2026-12-23 19:39:34.400010

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'dbf06aed02d5'
down_revision: Union[str, Sequence[str], None] = '576f19209243'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


NAMING_CONVENTION = {
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
}


def upgrade() -> None:
    """Upgrade schema."""
    bind = op.get_bind()
    existing_fks = sa.inspect(bind).get_foreign_keys("datasets")
    fk_names_to_drop: list[str] = []
    for fk in existing_fks:
        if fk.get("name"):
            fk_names_to_drop.append(fk["name"])
        elif fk.get("constrained_columns") == ["draft_id"]:
            fk_names_to_drop.append("fk_datasets_draft_id_drafts")
        elif fk.get("constrained_columns") == ["recipe_id"]:
            fk_names_to_drop.append("fk_datasets_recipe_id_recipes")

    with op.batch_alter_table("datasets", recreate="always", naming_convention=NAMING_CONVENTION) as batch_op:
        for fk_name in fk_names_to_drop:
            batch_op.drop_constraint(fk_name, type_="foreignkey")
        batch_op.alter_column("draft_id", existing_type=sa.String(length=36), nullable=True)
        batch_op.create_foreign_key(
            "fk_datasets_draft_id_drafts",
            "drafts",
            ["draft_id"],
            ["id"],
            ondelete="SET NULL",
        )
        batch_op.create_foreign_key(
            "fk_datasets_recipe_id_recipes",
            "recipes",
            ["recipe_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("datasets", recreate="always", naming_convention=NAMING_CONVENTION) as batch_op:
        batch_op.drop_constraint("fk_datasets_draft_id_drafts", type_="foreignkey")
        batch_op.drop_constraint("fk_datasets_recipe_id_recipes", type_="foreignkey")
        batch_op.alter_column("draft_id", existing_type=sa.String(length=36), nullable=False)
        batch_op.create_foreign_key("fk_datasets_draft_id_drafts", "drafts", ["draft_id"], ["id"])
        batch_op.create_foreign_key("fk_datasets_recipe_id_recipes", "recipes", ["recipe_id"], ["id"])
