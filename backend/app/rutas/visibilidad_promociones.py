from fastapi import APIRouter, Depends, HTTPException, Query

from app.controladores.controlador_visibilidad_promocion import ControladorVisibilidadPromocion, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.visibilidad import CambioVisibilidad
from app.rutas.sesion import sesion_comercio

router = APIRouter(prefix="/comercios/promociones", tags=["Visibilidad de promociones"])
controlador = ControladorVisibilidadPromocion()

CODIGO_HTTP = {"comercio": 404, "aprobacion": 403, "promocion": 404, "1.a": 409, "estado": 409}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("")
def listar_promociones(filtro: str = Query("Activas", max_length=10), pagina: int = Query(1, ge=1, le=10000),
                       ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.listar(ses.id_usuario, filtro, pagina)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.put("/{id_promocion}/visibilidad")
def cambiar_visibilidad(id_promocion: int, datos: CambioVisibilidad, ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.cambiar_visibilidad(ses.id_usuario, id_promocion, datos.visible)
    except ErrorCasoDeUso as e:
        raise error_http(e)