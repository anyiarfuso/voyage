from pydantic import BaseModel


class CambioConfiguracion(BaseModel):
    activa: bool