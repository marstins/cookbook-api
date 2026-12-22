from datetime import datetime

from pydantic import BaseModel


class DraftBase(BaseModel):
    instructions: str


class DraftIngredient(BaseModel):
    description: str
    section: str | None = None
    position: int


class DraftCreate(DraftBase):
    author_id: str
    ingredients: str
    title: str | None = None
    description: str | None = None
    instructions: str | None = None
    tags: str
    source_text: str


class DraftUpdate(DraftBase):
    description: str | None = None
    ingredients: str | None = None
    title: str | None = None
    instructions: str | None = None
    tags: str | None = None
    converted_at: datetime | None = None


class DraftPublic(DraftBase):
    id: str
    author_id: str
    title: str | None = None
    ingredients: list[DraftIngredient]
    description: str | None = None
    instructions: str | None = None
    is_vegetarian: bool
    is_vegan: bool
    is_gluten_free: bool
    is_lactose_free: bool
    is_draft: bool
    created_at: datetime


class Draft(DraftBase):
    id: str
    author_id: str
    ingredients: str
    title: str | None = None
    description: str | None = None
    instructions: str | None = None
    tags: str
    created_at: datetime
