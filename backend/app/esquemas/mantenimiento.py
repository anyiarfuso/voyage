from datetime import datetime

from pydantic import BaseModel, Field


class AvisoMantenimiento(BaseModel):
    mensaje: str = Field(max_length=200)
    hasta: datetime