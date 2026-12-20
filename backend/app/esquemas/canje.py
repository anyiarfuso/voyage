from pydantic import BaseModel, Field


class CodigoCanje(BaseModel):
    codigo: str = Field(min_length=1, max_length=30)