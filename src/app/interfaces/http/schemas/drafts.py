from typing import Literal

from pydantic import BaseModel, Field, field_validator
from pydantic.config import ConfigDict

_DATA_URI = r"^data:(image/jpeg|image/png|application/pdf);base64,[A-Za-z0-9+/]+=*$"

DraftTag = Literal["vegan", "vegetarian", "gluten_free", "lactose_free"]


class CreateDraftSchema(BaseModel):
    model_config = ConfigDict(title="CreateDraftSchema")

    source_data: str = Field(min_length=1, pattern=_DATA_URI, title="Arquivo com Receita")


class DraftIngredientSchema(BaseModel):
    model_config = ConfigDict(title="DraftIngredientSchema")

    description: str = Field(min_length=1, title="Descrição do ingrediente")
    section: str | None = Field(default=None, min_length=1, max_length=30, title="Seção do ingrediente")
    position: int = Field(ge=0, title="Posição do ingrediente na lista e/ou seção")


def _validate_position_in_section(data: list[DraftIngredientSchema]) -> list[DraftIngredientSchema]:
    section_positions: dict[str | None, list[int]] = {}
    for item in data:
        section_positions.setdefault(item.section, []).append(item.position)

    for positions in section_positions.values():
        if len(positions) != len(set(positions)):
            raise ValueError("não pode haver ingredientes com a mesma posição na mesma seção")

    return data


class UpdateDraftSchema(BaseModel):
    model_config = ConfigDict(title="UpdateDraftSchema")

    title: str | None = Field(default=None, max_length=255, title="Título da receita")
    description: str | None = Field(default=None, max_length=255, title="Descrição da receita")
    ingredients: list[DraftIngredientSchema] = Field(title="Lista de ingredientes")
    instructions: str | None = Field(default=None, title="Instruções da receita")
    tags: list[DraftTag] = Field(default_factory=list, title="Tags da receita")

    @field_validator("ingredients", mode="after")
    @classmethod
    def validate_position_in_section(cls, data: list[DraftIngredientSchema]) -> list[DraftIngredientSchema]:
        return _validate_position_in_section(data)
