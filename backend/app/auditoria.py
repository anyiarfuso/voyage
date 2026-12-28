import json
import logging
import re
from datetime import datetime

from starlette.concurrency import run_in_threadpool
from starlette.responses import Response

from app.dispositivos import describir, ocultar_ip
from app.dominio.sesion import Sesion
from app.persistencia.auditoria_dao import AuditoriaDao

dao = AuditoriaDao()
registro = logging.getLogger("voyage.auditoria")

REGLAS = [
    ("POST", re.compile(r"/admin/solicitudes/([^/]{1,20})/aprobar"), "Solicitudes", "Aprobó el alta de {comercio}"),
    ("POST", re.compile(r"/admin/solicitudes/([^/]{1,20})/rechazar"), "Solicitudes", "Rechazó el alta de {comercio}"),
    ("POST", re.compile(r"/admin/respaldos"), "Respaldos", "Hizo un respaldo manual de la base"),
    ("GET", re.compile(r"/admin/panel/informe"), "Descargas", "Descargó el informe PDF del panel"),
    ("GET", re.compile(r"/admin/panel/excel"), "Descargas", "Descargó el Excel del panel"),
    ("GET", re.compile(r"/admin/mapa/excel"), "Descargas", "Descargó el Excel del mapa de actividad"),
    ("POST", re.compile(r"/mis-datos"), "Cuenta", "Descargó una copia de sus datos"),
    ("POST", re.compile(r"/cuenta/contrasenia"), "Cuenta", "Cambió su contraseña"),
    ("PUT", re.compile(r"/cuenta/datos-personales"), "Cuenta", "Modificó sus datos personales"),
    ("POST", re.compile(r"/sesion/abiertas/cerrar-otras"), "Sesiones", "Cerró sus otras sesiones"),
    ("POST", re.compile(r"/sesion/abiertas/\d+/cerrar"), "Sesiones", "Cerró una de sus sesiones abiertas"),
    ("POST", re.compile(r"/sesion/cerrar"), "Sesiones", "Cerró sesión"),
]


def ip_de(request):
    return ocultar_ip(request.client.host if request.client else "desconocida")


def anotar(id_usuario, categoria, detalle, ip):
    try:
        return dao.anotar(id_usuario, categoria, detalle[:200], ip, datetime.now().replace(microsecond=0))
    except Exception:
        registro.exception("No se pudo guardar el registro de auditoría")
        return False


def sesion_de(request):
    cabecera = request.headers.get("authorization", "")
    if not cabecera.lower().startswith("bearer "):
        return None
    return Sesion.desde_token(cabecera[7:].strip())


def detalle_de(plantilla, coincidencia):
    if "{comercio}" not in plantilla:
        return plantilla
    cuit = coincidencia.group(1)
    try:
        nombre = dao.nombre_comercio(cuit)
    except Exception:
        nombre = None
    return plantilla.format(comercio=f"{nombre} (CUIT {cuit})" if nombre else f"CUIT {cuit}")


def anotar_regla(ses, plantilla, categoria, coincidencia, ip):
    anotar(ses.id_usuario, categoria, detalle_de(plantilla, coincidencia), ip)


async def anotar_inicio(request, respuesta):
    cuerpo = b"".join([parte async for parte in respuesta.body_iterator])
    nueva = Response(content=cuerpo, status_code=respuesta.status_code, headers=dict(respuesta.headers),
                     media_type=respuesta.media_type)
    try:
        ses = Sesion.desde_token(json.loads(cuerpo).get("token_sesion") or "")
    except (ValueError, AttributeError):
        ses = None
    if ses is not None and ses.rol == "Administrador":
        detalle = f"Inició sesión desde {describir(request.headers.get('user-agent', ''))}"
        await run_in_threadpool(anotar, ses.id_usuario, "Accesos", detalle, ip_de(request))
    return nueva


async def registrar(request, call_next):
    respuesta = await call_next(request)
    if not 200 <= respuesta.status_code < 300:
        return respuesta
    metodo, ruta = request.method, request.url.path
    if metodo == "POST" and ruta == "/sesion":
        return await anotar_inicio(request, respuesta)
    for metodo_regla, patron, categoria, plantilla in REGLAS:
        coincidencia = patron.fullmatch(ruta) if metodo == metodo_regla else None
        if coincidencia:
            ses = sesion_de(request)
            if ses is not None and ses.rol == "Administrador":
                await run_in_threadpool(anotar_regla, ses, plantilla, categoria, coincidencia, ip_de(request))
            break
    return respuesta