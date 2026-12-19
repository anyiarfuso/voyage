from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class DatosViajeGrupal(BaseModel):
    nombre_grupo: Optional[str] = Field(default=None, max_length=100)
    descripcion: Optional[str] = Field(default=None, max_length=500)
    id_ciudad: Optional[int] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    presupuesto_medio: Optional[float] = Field(default=None, gt=0, le=100000000)