from typing import Optional

from pydantic import BaseModel, Field


class CambiosDatos(BaseModel):
    nombre_completo: str = Field(max_length=100)
    mail: str = Field(max_length=100)
    dni: Optional[str] = Field(default=None, max_length=15)
    telefono: Optional[str] = Field(default=None, max_length=30)
    telefono_emergencia: Optional[str] = Field(default=None, max_length=30)


class CambioContrasenia(BaseModel):
    contrasenia_actual: str = Field(max_length=72)
    contrasenia: str = Field(max_length=72)
    repeticion_contrasenia: str = Field(max_length=72)

class ConfirmacionEliminacion(BaseModel):
    contrasenia: str = Field(max_length=72)