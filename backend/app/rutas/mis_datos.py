from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from app.controladores.controlador_mis_datos import ControladorMisDatos, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_actual

router = APIRouter(prefix="/mis-datos", tags=["Mis datos"])
controlador = ControladorMisDatos()


class PedidoMisDatos(BaseModel):
    contrasenia: str = Field(..., max_length=72)


@router.post("")
def descargar_mis_datos(pedido: PedidoMisDatos, ses: Sesion = Depends(sesion_actual)):
    try:
        contenido, nombre = controlador.exportar(ses.id_usuario, pedido.contrasenia)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=400, detail={"codigo": e.codigo, "mensaje": e.mensaje})
    return Response(content=contenido, media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"', "Cache-Control": "no-store"})