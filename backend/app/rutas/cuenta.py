from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.controladores.controlador_cuenta import ControladorCuenta, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.cuenta import CambioContrasenia, CambiosDatos, ConfirmacionEliminacion
from app.rutas.sesion import sesion_actual

router = APIRouter(prefix="/cuenta", tags=["Cuenta"])
controlador = ControladorCuenta()

CODIGO_HTTP = {"2.a": 400, "2.b": 400, "2.c": 400, "2.b.1.a": 409, "impedimentos": 409, "rol": 403}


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
            ses.id_usuario, ses.rol, datos.contrasenia_actual, datos.contrasenia, datos.repeticion_contrasenia
        )
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.put("/foto")
async def cambiar_foto(foto: UploadFile = File(...), ses: Sesion = Depends(sesion_actual)):
    contenido = await foto.read(5 * 1024 * 1024 + 1)
    try:
        return controlador.cambiar_foto(ses.id_usuario, foto.content_type, contenido)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.delete("/foto")
def eliminar_foto(ses: Sesion = Depends(sesion_actual)):
    return controlador.eliminar_foto(ses.id_usuario)


@router.get("/eliminacion")
def verificar_eliminacion(ses: Sesion = Depends(sesion_actual)):
    try:
        return controlador.verificar_eliminacion(ses.id_usuario, ses.rol)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/eliminacion")
def eliminar_cuenta(datos: ConfirmacionEliminacion, ses: Sesion = Depends(sesion_actual)):
    try:
        return controlador.eliminar_cuenta(ses.id_usuario, ses.rol, datos.contrasenia)
    except ErrorCasoDeUso as e:
        raise error_http(e)