from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class NuevaPropuesta(BaseModel):
    fecha: date
    id_poi: int
    hora_inicio: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    fecha_cierre_votacion: datetime
    comentario: Optional[str] = Field(None, max_length=200)