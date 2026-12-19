from pydantic import BaseModel, Field


class RechazoSolicitud(BaseModel):
    motivo: str = Field(default="", max_length=1000)