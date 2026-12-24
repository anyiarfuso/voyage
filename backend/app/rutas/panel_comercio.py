from fastapi import APIRouter, Depends, HTTPException, Query

from app.controladores.controlador_panel_comercio import ControladorPanelComercio, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_comercio

router = APIRouter(prefix="/comercios", tags=["Panel del comercio"])
controlador = ControladorPanelComercio()

CODIGO_HTTP = {"comercio": 404, "aprobacion": 403, "promocion": 404}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/promociones/{id_promocion}/detalle")
def detalle_promocion(id_promocion: int, ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.detalle_promocion(ses.id_usuario, id_promocion)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/buscar")
def buscar(texto: str = Query("", max_length=50), ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.buscar(ses.id_usuario, texto)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/canjes/resumen")
def resumen_canjes(periodo: str = Query("Hoy", max_length=10), estado: str = Query("Todos", max_length=10),
                   pagina: int = Query(1, ge=1, le=10000), ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.canjes(ses.id_usuario, periodo, estado, pagina)
    except ErrorCasoDeUso as e:
        raise error_http(e)



@router.get("/canjes/proyeccion")
def proyeccion_canjes(ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.proyeccion(ses.id_usuario)
    except ErrorCasoDeUso as e:
        raise error_http(e)



@router.get("/clientes/perfiles")
def perfiles_clientes(ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.perfiles_clientes(ses.id_usuario)
    except ErrorCasoDeUso as e:
        raise error_http(e)



@router.get("/canjes/horas-pico")
def horas_pico(ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.horas_pico(ses.id_usuario)
    except ErrorCasoDeUso as e:
        raise error_http(e)



@router.get("/canjes/ultimos-30-dias")
def resumen_reciente(ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.resumen_reciente(ses.id_usuario)
    except ErrorCasoDeUso as e:
        raise error_http(e)