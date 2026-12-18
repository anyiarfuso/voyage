from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_cuenta import ControladorCuenta, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.cuenta import CambioContrasenia, CambiosDatos
from app.rutas.sesion import sesion_actual

router = APIRouter(prefix="/cuenta", tags=["Cuenta"])
controlador = ControladorCuenta()

CODIGO_HTTP = {"2.a": 400, "2.b": 400, "2.c": 400, "2.b.1.a": 409}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/datos-personales")
def obtener_datos_personales(ses: Sesion = Depends(sesion_actual)):
    return controlador.obtener_datos_personales(ses.id_usuario)


@router.put("/datos-personales")
def modificar_datos_personales(cambios: CambiosDatos, ses: Sesion = Depends(sesion_actual)):
    try:
        return controlador.modificar_datos_personales(ses.id_usuario, cambios.model_dump())
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/contrasenia")
def cambiar_contrasenia(datos: CambioContrasenia, ses: Sesion = Depends(sesion_actual)):
    try:
        return controlador.cambiar_contrasenia(
            ses.id_usuario, datos.contrasenia_actual, datos.contrasenia, datos.repeticion_contrasenia
        )
    except ErrorCasoDeUso as e:
        raise error_http(e)