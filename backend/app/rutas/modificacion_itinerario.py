from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query

from app.controladores.controlador_modificar_itinerario import ControladorModificarItinerario, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.modificacion import NuevaActividad, NuevoHorario
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/itinerarios", tags=["Modificar itinerario"])
controlador = ControladorModificarItinerario()

CODIGO_HTTP = {"itinerario": 404, "actividad": 404, "dia": 404, "lugar": 400, "precondicion": 403, "2.a": 409, "3.a": 409, "hora": 400}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones, "detalle": e.detalle},
    )


@router.get("/{id_itinerario}")
def ver_itinerario(id_itinerario: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.ver(ses.id_usuario, id_itinerario)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{id_itinerario}/actividades/{id_actividad}/mover")
def mover_actividad(id_itinerario: int, id_actividad: int, datos: NuevoHorario, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.mover(ses.id_usuario, id_itinerario, id_actividad, datos.hora_inicio)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{id_itinerario}/actividades/{id_actividad}/eliminar")
def eliminar_actividad(id_itinerario: int, id_actividad: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.eliminar(ses.id_usuario, id_itinerario, id_actividad)
    except ErrorCasoDeUso as e:
        raise error_http(e)



@router.get("/{id_itinerario}/dias/{fecha}/lugares")
def lugares_para_agregar(id_itinerario: int, fecha: date, texto: str = Query("", max_length=100),
                         ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.lugares(ses.id_usuario, id_itinerario, fecha, texto)
    except ErrorCasoDeUso as e:
        raise error_http(e)

@router.post("/{id_itinerario}/dias/{fecha}/actividades")
def agregar_actividad(id_itinerario: int, fecha: date, datos: NuevaActividad, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.agregar(ses.id_usuario, id_itinerario, fecha, datos.id_poi, datos.hora_inicio)
    except ErrorCasoDeUso as e:
        raise error_http(e)