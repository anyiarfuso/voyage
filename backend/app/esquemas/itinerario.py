from datetime import date
from typing import Literal

from pydantic import BaseModel


class SolicitudItinerario(BaseModel):
    """solicitud-itinerario (diccionario de datos del CUU01, paso 1)"""
    id_ciudad: int
    fecha_inicio: date
    fecha_fin: date
    presupuesto_maximo: Literal["Bajo", "Medio", "Alto"]

class SolicitudItinerarioGrupal(BaseModel):
    presupuesto_maximo: Literal["Bajo", "Medio", "Alto"]