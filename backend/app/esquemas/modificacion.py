from pydantic import BaseModel, Field


class NuevoHorario(BaseModel):
    hora_inicio: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")


class NuevaActividad(BaseModel):
    id_poi: int
    hora_inicio: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")