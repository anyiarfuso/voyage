import logging
import threading
import time
from datetime import datetime
from urllib.parse import urlparse

import requests

from app.persistencia.conexion import obtener_conexion

SERVICIOS = {
    "api.open-meteo.com": "Clima",
    "api.opentripmap.com": "Lugares",
    "api.geoapify.com": "Mapas y rutas",
    "generativelanguage.googleapis.com": "Inteligencia artificial",
    "es.wikivoyage.org": "Guía de viaje",
    "en.wikivoyage.org": "Guía de viaje",
    "www.wikidata.org": "Popularidad",
    "wikimedia.org": "Popularidad",
}
PROVEEDORES = {
    "Inteligencia artificial": "Google Gemini",
    "Lugares": "OpenTripMap",
    "Mapas y rutas": "Geoapify",
    "Clima": "Open-Meteo",
    "Guía de viaje": "Wikivoyage",
    "Popularidad": "Wikidata y Wikimedia",
    "Correo": "Gmail (SMTP)",
}
TAMANIO_LOTE = 25

registro = logging.getLogger("voyage.monitoreo")
pendientes = []
candado = threading.Lock()
instalado = False


def servicio_de(url):
    try:
        return SERVICIOS.get(urlparse(url).hostname or "")
    except ValueError:
        return None


def detalle_http(codigo):
    if codigo in (401, 403):
        return f"Clave inválida o sin permiso (HTTP {codigo})"
    if codigo == 429:
        return "Límite de uso alcanzado (HTTP 429)"
    return f"Error del proveedor (HTTP {codigo})"


def detalle_error(error):
    if isinstance(error, requests.Timeout):
        return "Tardó demasiado en responder"
    if isinstance(error, requests.ConnectionError):
        return "No se pudo conectar"
    return type(error).__name__[:60]


def es_falla(codigo):
    return codigo >= 500 or codigo in (401, 403, 429)


def registrar(servicio, inicio, exitosa, detalle=None):
    fila = (servicio, datetime.now().replace(microsecond=0), int((time.perf_counter() - inicio) * 1000), exitosa, detalle)
    with candado:
        pendientes.append(fila)
        lleno = len(pendientes) >= TAMANIO_LOTE
    if lleno:
        volcar()


def volcar():
    with candado:
        lote = pendientes[:]
        pendientes.clear()
    if not lote:
        return 0
    try:
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.executemany(
                    "INSERT INTO LLAMADAS_SERVICIOS (servicio, fecha_hora, duracion_ms, exitosa, detalle) VALUES (%s, %s, %s, %s, %s)",
                    lote,
                )
            conexion.commit()
        finally:
            conexion.close()
    except Exception:
        registro.exception("No se pudieron guardar %s llamadas a servicios externos", len(lote))
        return 0
    return len(lote)


def instalar():
    global instalado
    if instalado:
        return
    original = requests.Session.request

    def medido(self, method, url, *args, **kwargs):
        servicio = servicio_de(url)
        if servicio is None:
            return original(self, method, url, *args, **kwargs)
        inicio = time.perf_counter()
        try:
            respuesta = original(self, method, url, *args, **kwargs)
        except Exception as error:
            registrar(servicio, inicio, False, detalle_error(error))
            raise
        falla = es_falla(respuesta.status_code)
        registrar(servicio, inicio, not falla, detalle_http(respuesta.status_code) if falla else None)
        return respuesta

    requests.Session.request = medido
    instalado = True