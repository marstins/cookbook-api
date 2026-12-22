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
        return

    def update(self, id: str, data: DatasetUpdate) -> None:
        dataset_orm = db.session.scalar(select(DatasetORM).where(DatasetORM.id == id))
        if dataset_orm is None:
            return None
        for key, value in data.model_dump().items():
            if hasattr(dataset_orm, key):
                setattr(dataset_orm, key, value)
        db.session.flush()
        db.session.refresh(dataset_orm)
        return

    def update_by_draft_id(self, draft_id: str, data: DatasetUpdate) -> None:
        dataset_orm = db.session.scalar(select(DatasetORM).where(DatasetORM.draft_id == draft_id))
        if dataset_orm is None:
            return None
        for key, value in data.model_dump().items():
            if hasattr(dataset_orm, key):
                setattr(dataset_orm, key, value)
        db.session.flush()
        db.session.refresh(dataset_orm)
        return
