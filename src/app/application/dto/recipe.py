from pydantic import BaseModel


class CreateIngredientDTO(BaseModel):
    description: str
    section: str | None = None
    position: int


class UpdateIngredientDTO(BaseModel):
    description: str
    section: str | None = None
    position: int


class CreateRecipeDTO(BaseModel):
    title: str
    description: str
    instructions: str
    is_public: bool
    ingredients: list[CreateIngredientDTO]
    tags: list[str]
    user_id: str
    draft_id: str | None = None


class UpdateRecipeDTO(BaseModel):
    title: str
    description: str
    instructions: str
    ingredients: list[UpdateIngredientDTO]
    is_public: bool
    tags: list[str]


class SaveRecipeDTO(BaseModel):
    recipe_id: str
    user_id: str


class RecipeFilterDTO(BaseModel):
    title: str | None = None
    description: str | None = None
    instructions: str | None = None
    tags: list[str] = []
    author_id: list[str] = []
    get_public: bool | None = None
    exclude_author_id: list[str] = []
