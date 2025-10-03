from pydantic import BaseModel

class Ingredient(BaseModel):
    list_of_ingredients: list[str]
    cuisine : str

class Receipe(BaseModel):
    recipe: str
    time : str
    procedure : str