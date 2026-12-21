from typing import Literal, Optional

from pydantic import BaseModel, Field


class NuevoVoto(BaseModel):
    valor_voto: Literal["A favor", "En contra"]
    comentario: Optional[str] = Field(None, max_length=200)