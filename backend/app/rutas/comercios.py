from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_alta_comercio import ControladorAltaComercio, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.comercio import SolicitudAltaComercial
from app.rutas.sesion import sesion_comercio

router = APIRouter(prefix="/comercios", tags=["Comercios"])
controlador = ControladorAltaComercio()

CODIGO_HTTP = {"1.b": 409, "2.a": 400, "2.b": 400, "2.c": 400, "4.a": 402, "local": 404, "comercio": 409}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/locales")
def buscar_locales(texto: str, ses: Sesion = Depends(sesion_comercio)):
    return controlador.buscar_locales(texto[:100])


@router.get("/locales/{id_poi}")
def seleccionar_local(id_poi: int, ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.seleccionar_local(ses.id_usuario, id_poi)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/alta")
def solicitar_alta(datos: SolicitudAltaComercial, ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.solicitar_alta(ses.id_usuario, datos.model_dump())
    except ErrorCasoDeUso as e:
        raise error_http(e)