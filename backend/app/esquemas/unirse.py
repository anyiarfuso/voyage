from pydantic import BaseModel, Field


class CodigoInvitacion(BaseModel):
    codigo: str = Field(min_length=1, max_length=20)