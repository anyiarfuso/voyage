from pydantic import BaseModel, Field


class CredencialesAcceso(BaseModel):
    mail: str = Field(max_length=100)
    contrasenia: str = Field(max_length=72)

class EnlaceAlerta(BaseModel):
    token: str = Field(min_length=10, max_length=100)