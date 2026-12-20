from typing import Optional

from pydantic import BaseModel, Field


class DatosReporte(BaseModel):
    motivo: Optional[str] = Field(None, max_length=100)
    comentario: Optional[str] = Field(None, max_length=2000)