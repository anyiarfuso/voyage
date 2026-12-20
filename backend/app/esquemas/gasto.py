from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, Field


class Participante(BaseModel):
    id_usuario: int
    monto_asignado: Optional[Decimal] = Field(None, max_digits=10, decimal_places=2)


class DatosGasto(BaseModel):
    monto: Optional[Decimal] = Field(None, max_digits=10, decimal_places=2)
    descripcion: Optional[str] = Field(None, max_length=200)
    categoria: Optional[str] = Field(None, max_length=20)
    id_pagador: Optional[int] = None
    modo: str = Field("Igual", max_length=10)
    participantes: List[Participante] = Field(default_factory=list, max_length=100)