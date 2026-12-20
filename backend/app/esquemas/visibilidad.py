from pydantic import BaseModel, StrictBool


class CambioVisibilidad(BaseModel):
    visible: StrictBool