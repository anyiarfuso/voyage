from fastapi import APIRouter, HTTPException

from app.controladores.controlador_registrar_usuario import ControladorRegistrarUsuario, ErrorCasoDeUso
from app.esquemas.registro import DatosRegistro, DatosRegistroComercio, TokenVerificacion

router = APIRouter(prefix="/registro", tags=["Registro"])
controlador = ControladorRegistrarUsuario()

CODIGO_HTTP = {"1.a": 400, "1.b": 409, "1.c": 400, "4.a": 410, "enlace": 404, "correo": 502}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.post("")
def registrar_usuario(datos: DatosRegistro):
    try:
        return controlador.registrar_usuario(
            datos.nombre_completo, datos.mail, datos.contrasenia, datos.acepta_terminos
        )
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/comercio")
def registrar_comercio(datos: DatosRegistroComercio):
    try:
        return controlador.registrar_usuario(
            datos.nombre_completo, datos.mail, datos.contrasenia, datos.acepta_terminos,
            rol="Comercio", telefono=datos.telefono,
        )
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/verificar")
def verificar_cuenta(datos: TokenVerificacion):
    try:
        return controlador.verificar_cuenta(datos.token)
    except ErrorCasoDeUso as e:
        raise error_http(e)