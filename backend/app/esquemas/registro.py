from pydantic import BaseModel, Field


class DatosRegistro(BaseModel):
    nombre_completo: str = Field(min_length=1, max_length=100)
    mail: str = Field(max_length=100)
    contrasenia: str = Field(max_length=72)
    acepta_terminos: bool


class DatosRegistroComercio(DatosRegistro):
    telefono: str = Field(min_length=6, max_length=30)


class TokenVerificacion(BaseModel):
    token: str = Field(max_length=100)