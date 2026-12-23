import json

from app.domain.models.aggregates.draft.draft import Draft
from app.infrastructure.persistence.models.draft_orm import DraftORM


class DraftMapper:
    def map_from_orm(self, draft_orm: DraftORM) -> Draft:
        raw_ingredients = json.loads(draft_orm.ingredients) if draft_orm.ingredients else []
        ingredients = [
            {**item, "position": index} if item.get("position") is None else item for index, item in enumerate(raw_ingredients)
        ]
        tags = json.loads(draft_orm.tags) if draft_orm.tags else []
        data = {
            "id": draft_orm.id,
            "title": draft_orm.title,
            "description": draft_orm.description,
            "instructions": draft_orm.instructions,
            "ingredients": ingredients,
            "tags": tags,
            "author_id": draft_orm.author_id,
            "created_at": draft_orm.created_at,
        }
        return Draft.model_validate(data)
