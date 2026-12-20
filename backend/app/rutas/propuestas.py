from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query

from app.controladores.controlador_proponer_actividad import ControladorProponerActividad, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.propuesta import NuevaPropuesta
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/itinerarios", tags=["Proponer actividad"])
controlador = ControladorProponerActividad()

CODIGO_HTTP = {"itinerario": 404, "dia": 404, "lugar": 400, "precondicion": 403, "2.a": 409, "3.a": 409, "3.b": 400, "hora": 400}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones, "detalle": e.detalle},
    )


@router.get("/{id_itinerario}/propuestas/lugares")
def lugares_para_proponer(id_itinerario: int, fecha: date, texto: str = Query("", max_length=100),
                          ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.lugares_para_proponer(ses.id_usuario, id_itinerario, fecha, texto)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{id_itinerario}/propuestas")
def proponer_actividad(id_itinerario: int, datos: NuevaPropuesta, ses: Sesion = Depends(sesion_viajero)):
    try:
        cierre = datos.fecha_cierre_votacion.replace(tzinfo=None, second=0, microsecond=0)
        return controlador.proponer(ses.id_usuario, id_itinerario, datos.fecha, datos.id_poi,
                                    datos.hora_inicio, cierre, datos.comentario)
    except ErrorCasoDeUso as e:
        raise error_http(e)