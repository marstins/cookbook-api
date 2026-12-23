import datetime
import json

from sqlalchemy import delete, select
from sqlalchemy.sql.functions import count

from app.domain.models.aggregates.draft.draft import Draft, DraftCreate, DraftUpdate
from app.infrastructure.persistence.database import db
from app.infrastructure.persistence.mappers.draft_mapper import DraftMapper
from app.infrastructure.persistence.models.draft_orm import DraftORM


class DraftRepository:
    def __init__(self, draft_mapper: DraftMapper) -> None:
        self._draft_mapper = draft_mapper

    def create(self, data: DraftCreate) -> Draft:
        draft = DraftORM(
            **{
                **data.model_dump(),
                "ingredients": json.dumps(
                    [ingredient.model_dump() for ingredient in data.ingredients],
                    ensure_ascii=False,
                ),
                "tags": json.dumps(data.tags, ensure_ascii=False),
            }
        )
        db.session.add(draft)
        db.session.flush()
        db.session.refresh(draft)
        return self._draft_mapper.map_from_orm(draft)

    def get_all(self) -> list[Draft]:
        drafts = db.session.scalars(
            select(DraftORM)
            .where(DraftORM.deleted_at.is_(None))
            .where(DraftORM.converted_at.is_(None))
            .order_by(DraftORM.created_at)
        ).all()
        return [self._draft_mapper.map_from_orm(draft) for draft in drafts]

    def count_public(self, exclude_author_id: str | None = None) -> int:
        stmt = select(count()).select_from(DraftORM).where(DraftORM.is_public.is_(True))
        if exclude_author_id is not None:
            stmt = stmt.where(DraftORM.author_id != exclude_author_id)
        return int(db.session.scalar(stmt) or 0)

    def count_by_author_id(self, author_id: str) -> int:
        total = db.session.scalar(select(count()).select_from(DraftORM).where(DraftORM.author_id == author_id))
        return int(total or 0)

    def update(self, draft_id: str, data: DraftUpdate) -> Draft | None:
        draft_orm = db.session.scalar(select(DraftORM).where(DraftORM.id == draft_id))
        if draft_orm is None:
            return None
        for key, value in data.model_dump().items():
            if not hasattr(draft_orm, key) or value is None:
                continue
            if key == "ingredients":
                value = json.dumps(value, ensure_ascii=False)
            elif key == "tags":
                value = json.dumps(value, ensure_ascii=False)
            setattr(draft_orm, key, value)
        db.session.flush()
        db.session.refresh(draft_orm)
        return self._draft_mapper.map_from_orm(draft_orm)

    def delete(self, draft_id: str) -> bool:
        draft_orm = db.session.scalar(select(DraftORM).where(DraftORM.id == draft_id))
        if draft_orm is None:
            return False
        draft_orm.deleted_at = datetime.datetime.now()
        db.session.flush()
        db.session.refresh(draft_orm)
        return True

    def get_all_by_author_id(self, author_id: str, offset: int, per_page: int) -> list[Draft]:
        drafts = db.session.scalars(
            select(DraftORM)
            .where(DraftORM.author_id == author_id)
            .where(DraftORM.deleted_at.is_(None))
            .where(DraftORM.converted_at.is_(None))
            .order_by(DraftORM.created_at)
            .offset(offset)
            .limit(per_page)
        ).all()
        return [self._draft_mapper.map_from_orm(draft) for draft in drafts]

    def get_all_ids_by_author(self, author_id: str) -> list[str]:
        drafts = db.session.scalars(select(DraftORM.id).where(DraftORM.author_id == author_id)).all()
        return list(drafts)

    def delete_all_by_author_id(self, author_id: str) -> None:
        draft_orm = db.session.scalars(select(DraftORM).where(DraftORM.author_id == author_id)).all()
        for draft in draft_orm:
            draft.deleted_at = datetime.datetime.now()
        db.session.flush()

    def hard_delete_all_by_author_id(self, author_id: str) -> None:
        db.session.execute(delete(DraftORM).where(DraftORM.author_id == author_id))
        db.session.flush()

    def get_by_id(self, draft_id: str) -> Draft | None:
        draft_orm = db.session.scalar(
            select(DraftORM)
            .where(DraftORM.id == draft_id)
            .where(DraftORM.deleted_at.is_(None))
            .where(DraftORM.converted_at.is_(None))
        )
        if draft_orm is None:
            return None
        return self._draft_mapper.map_from_orm(draft_orm)
