import uuid

from app.infrastructure.persistence.database import db


class RecipeORM(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    ingredients = db.Column(db.Text, nullable=False, default="[]")
    instructions = db.Column(db.Text, nullable=False)
    is_public = db.Column(db.Boolean, nullable=False, default=False)
    tags = db.Column(db.Text, nullable=False)
    author_id = db.Column(
        db.String(36),
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    original_recipe_id = db.Column(
        db.String(36),
        db.ForeignKey("recipes.id", ondelete="SET NULL"),
        nullable=True,
    )
    original_author_id = db.Column(
        db.String(36),
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    deleted_at = db.Column(db.DateTime, nullable=True)
    draft_id = db.Column(
        db.String(36),
        db.ForeignKey("drafts.id", ondelete="SET NULL"),
        nullable=True,
    )

    author = db.relationship(
        "UserORM",
        back_populates="created_recipes",
        foreign_keys=[author_id],
    )

    original_author = db.relationship(
        "UserORM",
        back_populates="original_recipe_author",
        foreign_keys=[original_author_id],
    )

    draft = db.relationship(
        "DraftORM",
        foreign_keys=[draft_id],
    )
