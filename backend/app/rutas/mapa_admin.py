from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.controladores.controlador_mapa_admin import ControladorMapaAdmin, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_administrador

router = APIRouter(prefix="/admin/mapa", tags=["Mapa de actividad"])
controlador = ControladorMapaAdmin()
CODIGO_HTTP = {"periodo": 422, "ciudad": 404}


@router.get("")
def ver_mapa(periodo: str = Query("90", max_length=10), ciudad: Optional[int] = Query(None, ge=1),
             ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.mapa(periodo, ciudad)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=CODIGO_HTTP[e.codigo], detail={"codigo": e.codigo, "mensaje": e.mensaje})