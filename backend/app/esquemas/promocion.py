from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field


class DatosPromocion(BaseModel):
    tipo_beneficio: str = Field(max_length=15)
    titulo_promo: Optional[str] = Field(default=None, max_length=100)
    descripcion: Optional[str] = Field(default=None, max_length=500)
    porcentaje_descuento: Optional[float] = None
    monto_descuento: Optional[float] = Field(default=None, le=100000000)
    compra_minima: Optional[float] = Field(default=None, le=100000000)
    dias_validos: Optional[List[str]] = Field(default=None, max_length=7)
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    cantidad_max_canjes: Optional[int] = Field(default=None, le=1000000)