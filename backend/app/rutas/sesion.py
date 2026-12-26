import logging
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from app import config
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.controladores.controlador_iniciar_sesion import ControladorIniciarSesion, ErrorCasoDeUso
from app.controladores.controlador_alerta_dispositivo import ControladorAlertaDispositivo, ErrorCasoDeUso as ErrorAlerta
from app.controladores.controlador_sesiones_abiertas import ControladorSesionesAbiertas, ErrorCasoDeUso as ErrorSesiones
from app.dominio.sesion import Sesion
from app.esquemas.sesion import CredencialesAcceso, EnlaceAlerta
from app.persistencia.usuario_dao import UsuarioDao

router = APIRouter(prefix="/sesion", tags=["Sesión"])
controlador = ControladorIniciarSesion()
controlador_alerta = ControladorAlertaDispositivo()
controlador_sesiones = ControladorSesionesAbiertas()
usuario_dao = UsuarioDao()
CODIGO_HTTP = {"1.a": 401, "1.b": 403, "1.c": 403, "1.d": 429}
log_accesos = logging.getLogger("accesos")
if not log_accesos.handlers:
    manejador = logging.FileHandler(config.ARCHIVO_LOG_ACCESOS, encoding="utf-8")
    manejador.setFormatter(logging.Formatter("%(asctime)s | %(message)s", "%Y-%m-%d %H:%M:%S"))
    log_accesos.addHandler(manejador)
    log_accesos.setLevel(logging.INFO)
    log_accesos.propagate = False


def registrar_acceso(request, mail, resultado):
    ip = request.client.host if request.client else "desconocida"
    mail_limpio = mail.replace("\r", " ").replace("\n", " ").strip()[:100]
    log_accesos.info("%s | %s | %s", resultado, mail_limpio, ip)

@router.post("")
def iniciar_sesion(credenciales: CredencialesAcceso, request: Request):
    try:
        ip = request.client.host if request.client else "desconocida"
        respuesta = controlador.iniciar_sesion(credenciales.mail, credenciales.contrasenia, ip, request.headers.get("user-agent", ""))
        registrar_acceso(request, credenciales.mail, "EXITOSO DISPOSITIVO NUEVO" if respuesta["dispositivo_nuevo"] else "EXITOSO")
        return respuesta
    except ErrorCasoDeUso as e:
        registrar_acceso(request, credenciales.mail, f"FALLIDO {e.codigo}")
        raise HTTPException(
            status_code=CODIGO_HTTP.get(e.codigo, 400),
            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones, **e.datos},
        )

@router.post("/no-fui-yo")
def no_fui_yo(datos: EnlaceAlerta):
    try:
        return controlador_alerta.no_fui_yo(datos.token)
    except ErrorAlerta as e:
        raise HTTPException(status_code=400, detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": None})

esquema_token = HTTPBearer(auto_error=False)


def sesion_actual(request: Request, credenciales: HTTPAuthorizationCredentials = Depends(esquema_token)):
    ses = Sesion.desde_token(credenciales.credentials) if credenciales else None
    ip = request.client.host if request.client else "desconocida"
    if ses is None or not controlador_sesiones.validar(ses, request.headers.get("user-agent", ""), ip):
        raise HTTPException(
            status_code=401,
            detail={"codigo": "sesion", "mensaje": "Tu sesión venció. Volvé a iniciar sesión", "opciones": None},
        )
    return ses


def sesion_viajero(ses: Sesion = Depends(sesion_actual)):
    if ses.rol != "Viajero":
        raise HTTPException(
            status_code=403,
            detail={"codigo": "rol", "mensaje": "Esta función es solo para viajeros", "opciones": None},
        )
    return ses



def sesion_comercio(ses: Sesion = Depends(sesion_actual)):
    if ses.rol != "Comercio":
        raise HTTPException(
            status_code=403,
            detail={"codigo": "rol", "mensaje": "Esta función es solo para comercios", "opciones": None},
        )
    return ses


def sesion_administrador(ses: Sesion = Depends(sesion_actual)):
    if ses.rol != "Administrador":
        raise HTTPException(
            status_code=403,
            detail={"codigo": "rol", "mensaje": "Esta función es solo para administradores", "opciones": None},
        )
    return ses



@router.get("/abiertas")
def ver_sesiones_abiertas(ses: Sesion = Depends(sesion_actual)):
    return controlador_sesiones.listar(ses)


@router.post("/abiertas/cerrar-otras")
def cerrar_otras_sesiones(ses: Sesion = Depends(sesion_actual)):
    try:
        return controlador_sesiones.cerrar_otras(ses)
    except ErrorSesiones as e:
        raise HTTPException(status_code=409, detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": None})


@router.post("/abiertas/{id_sesion}/cerrar")
def cerrar_una_sesion(id_sesion: int, ses: Sesion = Depends(sesion_actual)):
    try:
        return controlador_sesiones.cerrar(ses, id_sesion)
    except ErrorSesiones as e:
        raise HTTPException(status_code=409 if e.codigo == "actual" else 404, detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": None})


@router.post("/cerrar")
def cerrar_sesion_actual(ses: Sesion = Depends(sesion_actual)):
    return controlador_sesiones.cerrar_actual(ses)