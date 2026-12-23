from sqlalchemy import select, update

from app.domain.models.aggregates.dataset.dataset import DatasetCreate, DatasetUpdate
from app.infrastructure.persistence.database import db
from app.infrastructure.persistence.models.dataset_orm import DatasetORM


class DatasetRepository:
    def create(self, data: DatasetCreate) -> None:
        dataset = DatasetORM(**data.model_dump())
        db.session.add(dataset)
        db.session.flush()
        db.session.refresh(dataset)

    def update(self, dataset_id: str, data: DatasetUpdate) -> None:
        dataset_orm = db.session.scalar(select(DatasetORM).where(DatasetORM.id == dataset_id))
        if dataset_orm is None:
            return
        for key, value in data.model_dump().items():
            if hasattr(dataset_orm, key):
                setattr(dataset_orm, key, value)
        db.session.flush()
        db.session.refresh(dataset_orm)

    def update_by_draft_id(self, draft_id: str, data: DatasetUpdate) -> None:
        dataset_orm = db.session.scalar(select(DatasetORM).where(DatasetORM.draft_id == draft_id))
        if dataset_orm is None:
            return
        for key, value in data.model_dump().items():
            if hasattr(dataset_orm, key):
                setattr(dataset_orm, key, value)
        db.session.flush()
        db.session.refresh(dataset_orm)

    def nullify_by_recipe_ids(self, recipe_ids: list[str]) -> None:
        if not recipe_ids:
            return
        db.session.execute(update(DatasetORM).where(DatasetORM.recipe_id.in_(recipe_ids)).values(recipe_id=None))
        db.session.flush()

    def nullify_by_draft_ids(self, draft_ids: list[str]) -> None:
        if not draft_ids:
            return
        db.session.execute(update(DatasetORM).where(DatasetORM.draft_id.in_(draft_ids)).values(draft_id=None))
        db.session.flush()
