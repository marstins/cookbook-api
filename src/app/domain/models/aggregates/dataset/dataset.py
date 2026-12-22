from pydantic import BaseModel


class DatasetCreate(BaseModel):
    input_text: str
    draft_id: str


class DatasetUpdate(BaseModel):
    output_text: str
    recipe_id: str
