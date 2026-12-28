import math
import time
from collections import deque
from threading import Lock

from fastapi.responses import JSONResponse

from app import config

VENTANA = 60
MAXIMO_CLAVES = 10000


def es_acceso(metodo, ruta):
    return metodo == "POST" and ruta.startswith(("/sesion", "/registro", "/recuperacion"))


def es_ia(metodo, ruta):
    return metodo == "POST" and (ruta == "/itinerarios/propuesta" or ruta.startswith("/itinerarios/propuesta-grupal/"))


def es_formulario(metodo, ruta):
    return metodo == "POST" and ruta in ("/soporte/consultas", "/cuenta/contrasenia", "/cuenta/eliminacion", "/mis-datos")


REGLAS = [
    ("acceso", 10, es_acceso, "Hiciste demasiados intentos seguidos. Esperá un minuto y volvé a probar."),
    ("ia", 5, es_ia, "Generaste muchos itinerarios seguidos. Esperá un minuto antes de pedir otro."),
    ("formulario", 5, es_formulario, "Enviaste muchos formularios seguidos. Esperá un minuto y volvé a probar."),
    ("general", 300, lambda metodo, ruta: True, "Hay demasiados pedidos desde tu conexión. Esperá un minuto y volvé a probar."),
]

registros = {}
candado = Lock()


def reiniciar():
    with candado:
        registros.clear()


def anotar(clave, maximo, ahora):
    with candado:
        if len(registros) > MAXIMO_CLAVES:
            for vieja in [k for k, v in registros.items() if not v or ahora - v[-1] > VENTANA]:
                del registros[vieja]
        marcas = registros.setdefault(clave, deque())
        while marcas and ahora - marcas[0] >= VENTANA:
            marcas.popleft()
        if len(marcas) >= maximo:
            return max(1, math.ceil(VENTANA - (ahora - marcas[0])))
        marcas.append(ahora)
        return 0


async def controlar(request, call_next):
    if not config.LIMITE_PEDIDOS or request.method == "OPTIONS":
        return await call_next(request)
    ip = request.client.host if request.client else "desconocido"
    ahora = time.monotonic()
    for nombre, maximo, aplica, mensaje in REGLAS:
        if not aplica(request.method, request.url.path):
            continue
        espera = anotar((nombre, ip), maximo, ahora)
        if espera:
            return JSONResponse(
                status_code=429,
                content={"detail": {"codigo": "limite", "mensaje": mensaje}},
                headers={"Retry-After": str(espera)},
            )
    return await call_next(request)