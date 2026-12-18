from fastapi import APIRouter, HTTPException

from app.controladores.controlador_recuperar_contrasenia import ControladorRecuperarContrasenia, ErrorCasoDeUso
from app.esquemas.recuperacion import AperturaEnlace, CorreoRecuperacion, NuevaContrasenia

router = APIRouter(prefix="/recuperacion", tags=["Recuperar contraseña"])
controlador = ControladorRecuperarContrasenia()

CODIGO_HTTP = {"3.a": 410, "4.a": 400, "4.b": 400, "correo": 502}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.post("")
def solicitar_enlace(datos: CorreoRecuperacion):
    try:
        return controlador.solicitar_enlace(datos.mail)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/verificar")
def verificar_enlace(datos: AperturaEnlace):
    try:
        controlador.verificar_enlace(datos.token)
        return {"mensaje": "Ingresá tu contraseña nueva"}
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/nueva")
def crear_contrasenia(datos: NuevaContrasenia):
    try:
        return controlador.crear_contrasenia(datos.token, datos.contrasenia, datos.repeticion_contrasenia)
    except ErrorCasoDeUso as e:
        raise error_http(e)