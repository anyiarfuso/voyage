from pydantic import BaseModel, Field


class CorreoRecuperacion(BaseModel):
    mail: str = Field(max_length=100)


class AperturaEnlace(BaseModel):
    token: str = Field(max_length=100)


class NuevaContrasenia(BaseModel):
    token: str = Field(max_length=100)
    contrasenia: str = Field(max_length=72)
    repeticion_contrasenia: str = Field(max_length=72)