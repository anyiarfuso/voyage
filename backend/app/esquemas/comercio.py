from typing import Literal

from pydantic import BaseModel, Field


class SolicitudAltaComercial(BaseModel):
    id_poi: int
    cuit: str = Field(max_length=13)
    razon_social: str = Field(max_length=150)
    condicion_iva: Literal["Responsable inscripto", "Monotributista", "Exento"]
    domicilio_fiscal: str = Field(max_length=200)
    mail_facturacion: str = Field(max_length=100)
    telefono: str = Field(max_length=30)
    id_categoria_com: int
    id_plan: int
    acepta_contrato: bool