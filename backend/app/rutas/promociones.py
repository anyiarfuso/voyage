from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_cargar_promocion import ControladorCargarPromocion, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.promocion import DatosPromocion
from app.rutas.sesion import sesion_comercio

router = APIRouter(prefix="/comercios/promociones", tags=["Promociones"])
controlador = ControladorCargarPromocion()

CODIGO_HTTP = {"comercio": 404, "aprobacion": 403, "1.a": 403, "4.a": 400, "4.b": 400, "4.c": 400}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/formulario")
def ver_formulario(ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.ver_formulario(ses.id_usuario)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("")
def publicar_promocion(datos: DatosPromocion, ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.publicar(ses.id_usuario, datos.model_dump())
    except ErrorCasoDeUso as e:
        raise error_http(e)