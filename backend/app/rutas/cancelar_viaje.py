from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_cancelar_viaje import ControladorCancelarViaje, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/itinerarios", tags=["Cancelar viaje"])
controlador = ControladorCancelarViaje()

CODIGO_HTTP = {"itinerario": 404, "1.a": 403, "precondicion": 409}


def error_http(e):
    return HTTPException(status_code=CODIGO_HTTP.get(e.codigo, 400), detail={"codigo": e.codigo, "mensaje": e.mensaje})


@router.get("/{id_itinerario}/cancelar")
def preparar_cancelacion(id_itinerario: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.preparar(ses.id_usuario, id_itinerario)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{id_itinerario}/cancelar")
def cancelar_viaje(id_itinerario: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.cancelar(ses.id_usuario, id_itinerario)
    except ErrorCasoDeUso as e:
        raise error_http(e)