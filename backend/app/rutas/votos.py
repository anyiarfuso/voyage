from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_registrar_voto import ControladorRegistrarVoto, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.voto import NuevoVoto
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/itinerarios", tags=["Registrar voto"])
controlador = ControladorRegistrarVoto()

CODIGO_HTTP = {"itinerario": 404, "actividad": 404, "precondicion": 403, "3.b": 409}


def error_http(e):
    return HTTPException(status_code=CODIGO_HTTP.get(e.codigo, 400), detail={"codigo": e.codigo, "mensaje": e.mensaje})


@router.get("/{id_itinerario}/votaciones")
def votaciones_abiertas(id_itinerario: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.votaciones(ses.id_usuario, id_itinerario)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/{id_itinerario}/votaciones/{id_actividad}")
def panel_de_votos(id_itinerario: int, id_actividad: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.panel(ses.id_usuario, id_itinerario, id_actividad)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{id_itinerario}/votaciones/{id_actividad}")
def registrar_voto(id_itinerario: int, id_actividad: int, datos: NuevoVoto, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.votar(ses.id_usuario, id_itinerario, id_actividad, datos.valor_voto, datos.comentario)
    except ErrorCasoDeUso as e:
        raise error_http(e)