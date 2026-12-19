from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_viaje_grupal import ControladorViajeGrupal, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.viaje_grupal import DatosViajeGrupal
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/viajes-grupales", tags=["Viajes grupales"])
controlador = ControladorViajeGrupal()

CODIGO_HTTP = {"premium": 403, "2.a": 400, "2.b": 400, "grupo": 404, "codigo": 503}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/disponible")
def puede_crear(ses: Sesion = Depends(sesion_viajero)):
    return controlador.puede_crear(ses.id_usuario)


@router.post("")
def crear_viaje_grupal(datos: DatosViajeGrupal, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.crear_viaje_grupal(ses.id_usuario, datos.model_dump())
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/{id_grupo}")
def ver_viaje_grupal(id_grupo: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.ver_grupo(id_grupo, ses.id_usuario)
    except ErrorCasoDeUso as e:
        raise error_http(e)