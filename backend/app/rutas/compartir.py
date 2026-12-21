from fastapi import APIRouter, Depends, HTTPException, Path

from app.controladores.controlador_compartir_itinerario import ControladorCompartirItinerario, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_viajero

router = APIRouter(tags=["Compartir itinerario"])
controlador = ControladorCompartirItinerario()

CODIGO_HTTP = {"itinerario": 404, "enlace": 404, "precondicion": 409}


def error_http(e):
    return HTTPException(status_code=CODIGO_HTTP.get(e.codigo, 400), detail={"codigo": e.codigo, "mensaje": e.mensaje})


@router.post("/itinerarios/{id_itinerario}/compartir")
def compartir_itinerario(id_itinerario: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.compartir(ses.id_usuario, id_itinerario)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/compartido/{codigo}")
def ver_itinerario_compartido(codigo: str = Path(pattern=r"^[A-Za-z0-9_-]{16,40}$"),
                              costos: bool = False, promociones: bool = False):
    try:
        return controlador.ver_compartido(codigo, costos, promociones)
    except ErrorCasoDeUso as e:
        raise error_http(e)