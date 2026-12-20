from fastapi import APIRouter, Depends, HTTPException, Path

from app.controladores.controlador_canjear_promocion import ControladorCanjearPromocion, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.canje import CodigoCanje
from app.rutas.sesion import sesion_comercio, sesion_viajero

router = APIRouter(tags=["Canjes"])
controlador = ControladorCanjearPromocion()

CODIGO_HTTP = {
    "itinerario": 404, "promocion": 404, "2.a": 409, "comercio": 404, "aprobacion": 403, "suscripcion": 403,
    "3.a": 404, "3.b": 409, "3.c": 410, "intentos": 429,
}
CUIT = Path(pattern=r"^\d{2}-\d{8}-\d$")


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/itinerarios/{id_itinerario}/promociones")
def promociones_del_itinerario(id_itinerario: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.promociones_del_itinerario(ses.id_usuario, id_itinerario)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/promociones/{cuit}/{id_promocion}")
def detalle_promocion(id_promocion: int, cuit: str = CUIT, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.detalle(ses.id_usuario, cuit, id_promocion)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/promociones/{cuit}/{id_promocion}/codigo")
def emitir_codigo(id_promocion: int, cuit: str = CUIT, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.emitir_codigo(ses.id_usuario, cuit, id_promocion)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/comercios/canjes/validar")
def validar_codigo(datos: CodigoCanje, ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.validar_codigo(ses.id_usuario, datos.codigo)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/comercios/canjes")
def ultimos_canjes(ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.ultimos_canjes(ses.id_usuario)
    except ErrorCasoDeUso as e:
        raise error_http(e)