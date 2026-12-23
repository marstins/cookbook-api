import uuid

from app.infrastructure.persistence.database import db


class DatasetORM(db.Model):
    __tablename__ = "datasets"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    output_text = db.Column(db.Text, nullable=True)
    input_text = db.Column(db.Text, nullable=False)
    recipe_id = db.Column(
        db.String(36),
        db.ForeignKey("recipes.id", ondelete="SET NULL"),
        nullable=True,
    )
    draft_id = db.Column(
        db.String(36),
        db.ForeignKey("drafts.id", ondelete="SET NULL"),
        nullable=True,
    )
