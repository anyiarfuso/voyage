from typing import List, Literal

from pydantic import BaseModel, Field


class SeleccionInteres(BaseModel):
    id_categoria: int
    nivel_importancia: Literal["Bajo", "Medio", "Alto", "Muy alto"]


class IngresoPreferencias(BaseModel):
    seleccion_intereses: List[SeleccionInteres] = Field(max_length=50)
    presupuesto_diario: Literal["Bajo", "Medio", "Alto"]
    ritmo_viaje: Literal["Lento", "Moderado", "Intenso"]
    edad: int = Field(ge=1, le=120)