from typing import Literal, TypeVar

from pydantic import BaseModel, Field, field_validator
from pydantic.config import ConfigDict

RecipeTag = Literal["vegan", "vegetarian", "gluten_free", "lactose_free"]

_IngredientT = TypeVar("_IngredientT", "CreateIngredientSchema", "UpdateIngredientSchema")


def _validate_position_in_section(data: list[_IngredientT]) -> list[_IngredientT]:
    section_positions: dict[str | None, list[int]] = {}
    for item in data:
        section_positions.setdefault(item.section, []).append(item.position)

    for positions in section_positions.values():
        if len(positions) != len(set(positions)):
            raise ValueError("não pode haver ingredientes com a mesma posição na mesma seção")

    return data


class CreateIngredientSchema(BaseModel):
    model_config = ConfigDict(title="CreateIngredientSchema")

    description: str = Field(min_length=1, max_length=30, title="Descrição do ingrediente")
    section: str | None = Field(default=None, min_length=1, max_length=30, title="Seção do ingrediente")
    position: int = Field(ge=0, title="Posição do ingrediente na lista e/ou seção")


class CreateRecipeSchema(BaseModel):
    model_config = ConfigDict(title="CreateRecipeSchema")

    title: str = Field(min_length=1, max_length=40, title="Título da receita")
    description: str = Field(min_length=1, max_length=50, title="Descrição da receita")
    ingredients: list[CreateIngredientSchema] = Field(min_length=1, title="Lista de ingredientes")
    instructions: str = Field(min_length=1, max_length=1000, title="Instruções da receita")
    is_public: bool = Field(default=False, title="Status público da receita")
    tags: list[RecipeTag] = Field(title="Tags da receita")
    draft_id: str | None = Field(default=None, title="Id do rascunho que originou a receita")

    @field_validator("ingredients", mode="after")
    @classmethod
    def validate_position_in_section(cls, data: list[CreateIngredientSchema]) -> list[CreateIngredientSchema]:
        return _validate_position_in_section(data)


class SaveRecipeSchema(BaseModel):
    model_config = ConfigDict(title="SaveRecipeSchema")

    recipe_id: str = Field(max_length=36, title="Id da receita a ser salva")


class UpdateIngredientSchema(BaseModel):
    model_config = ConfigDict(title="UpdateIngredientSchema")

    description: str = Field(min_length=1, max_length=30, title="Descrição do ingrediente")
    section: str | None = Field(default=None, min_length=1, max_length=30, title="Seção do ingrediente")
    position: int = Field(ge=0, title="Posição do ingrediente na lista e/ou seção")


class UpdateRecipeSchema(BaseModel):
    model_config = ConfigDict(title="UpdateRecipeSchema")

    title: str = Field(min_length=1, max_length=40, title="Título da receita")
    description: str = Field(min_length=1, max_length=50, title="Descrição da receita")
    ingredients: list[UpdateIngredientSchema] = Field(min_length=1, title="Lista de ingredientes")
    instructions: str = Field(min_length=1, max_length=1000, title="Instruções da receita")
    is_public: bool = Field(default=False, title="Status público da receita")
    tags: list[RecipeTag] = Field(title="Tags da receita")

    @field_validator("ingredients", mode="after")
    @classmethod
    def validate_position_in_section(cls, data: list[UpdateIngredientSchema]) -> list[UpdateIngredientSchema]:
        return _validate_position_in_section(data)


class RecipeFilterSchema(BaseModel):
    model_config = ConfigDict(title="RecipeFilters")

    title: str | None = Field(default=None, min_length=1, max_length=40, title="Título da receita")
    description: str | None = Field(default=None, min_length=1, max_length=50, title="Descrição da receita")
    instructions: str = Field(default=None, min_length=1, max_length=1000, title="Instruções da receita")
    tags: list[RecipeTag] = Field(default_factory=list, title="Tags da receita")
    author_id: list[str] = Field(default_factory=list, title="Id do autor da receita")
