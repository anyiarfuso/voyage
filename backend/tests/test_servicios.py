from datetime import datetime, timedelta

import pytest
import requests
from requests.adapters import BaseAdapter
from requests.models import Response

from app import monitoreo
from app.controladores.controlador_servicios import ControladorServicios, percentil


class AdaptadorFalso(BaseAdapter):
    def __init__(self, codigo=200, error=None):
        super().__init__()
        self.codigo, self.error = codigo, error

    def send(self, pedido, **kwargs):
        if self.error:
            raise self.error
        respuesta = Response()
        respuesta.status_code = self.codigo
        respuesta.url = pedido.url
        respuesta.request = pedido
        return respuesta

    def close(self):
        pass


def sesion(codigo=200, error=None):
    s = requests.Session()
    s.mount("https://", AdaptadorFalso(codigo, error))
    return s


def llamadas(bd):
    monitoreo.volcar()
    return bd("SELECT servicio, exitosa, detalle, duracion_ms FROM LLAMADAS_SERVICIOS ORDER BY id_llamada")


def cargar(bd, servicio, cantidad, exitosa=True, duracion=300, hace_horas=1, detalle=None):
    fecha = datetime.now().replace(microsecond=0) - timedelta(hours=hace_horas)
    for i in range(cantidad):
        bd("INSERT INTO LLAMADAS_SERVICIOS (servicio, fecha_hora, duracion_ms, exitosa, detalle) VALUES (%s, %s, %s, %s, %s)",
           (servicio, fecha + timedelta(seconds=i), duracion, exitosa, detalle))


def ver(cliente, entrar):
    respuesta = cliente.get("/admin/servicios", headers=entrar("andres@voyage.test"))
    assert respuesta.status_code == 200, respuesta.text
    datos = respuesta.json()
    return datos, {s["servicio"]: s for s in datos["servicios"]}


@pytest.fixture(autouse=True)
def monitoreo_instalado():
    monitoreo.instalar()
    monitoreo.pendientes.clear()


def test_solo_lo_ve_el_administrador(cliente, entrar):
    assert cliente.get("/admin/servicios").status_code == 401
    assert cliente.get("/admin/servicios", headers=entrar("ana@voyage.test")).status_code == 403


def test_registra_llamadas_sin_guardar_la_url(bd):
    sesion().get("https://api.open-meteo.com/v1/forecast?apikey=SECRETO")
    sesion(429).post("https://generativelanguage.googleapis.com/v1beta/models/x:generateContent?key=SECRETO")
    sesion(404).get("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/x")
    with pytest.raises(requests.Timeout):
        sesion(error=requests.Timeout()).get("https://api.geoapify.com/v1/routematrix?apiKey=SECRETO")
    sesion().get("https://example.com/otra")
    filas = llamadas(bd)
    assert [(f["servicio"], bool(f["exitosa"])) for f in filas] == [
        ("Clima", True), ("Inteligencia artificial", False), ("Popularidad", True), ("Mapas y rutas", False)]
    assert filas[1]["detalle"] == "Límite de uso alcanzado (HTTP 429)"
    assert filas[3]["detalle"] == "Tardó demasiado en responder"
    assert all("SECRETO" not in (f["detalle"] or "") for f in filas)
    assert all(f["duracion_ms"] >= 0 for f in filas)


def test_estado_de_cada_servicio(cliente, entrar, bd):
    cargar(bd, "Clima", 10)
    cargar(bd, "Lugares", 6)
    cargar(bd, "Lugares", 4, exitosa=False, detalle="Error del proveedor (HTTP 503)", hace_horas=0)
    cargar(bd, "Mapas y rutas", 5, duracion=9000)
    cargar(bd, "Guía de viaje", 3, hace_horas=48)
    datos, servicios = ver(cliente, entrar)
    assert servicios["Clima"]["estado"] == "Operativo" and servicios["Clima"]["exito"] == 100
    assert servicios["Lugares"]["estado"] == "Con fallas" and servicios["Lugares"]["exito"] == 60
    assert servicios["Lugares"]["ultima_falla"]["detalle"] == "Error del proveedor (HTTP 503)"
    assert servicios["Mapas y rutas"]["estado"] == "Lento" and servicios["Mapas y rutas"]["p95_s"] == 9.0
    assert servicios["Guía de viaje"]["estado"] == "Sin datos" and servicios["Guía de viaje"]["llamadas"] == 0
    assert servicios["Inteligencia artificial"]["estado"] == "Sin datos"
    assert sum(d["llamadas"] for d in servicios["Guía de viaje"]["historial"]) == 3
    assert len(servicios["Clima"]["historial"]) == 7
    assert datos["servicios"][0]["servicio"] == "Lugares"
    assert datos["operativos"] == 1 and datos["con_problemas"] == 2 and datos["llamadas"] == 25
    assert datos["total_servicios"] == 7


def test_tres_fallas_seguidas_es_falla_aunque_haya_pocas_llamadas(cliente, entrar, bd):
    cargar(bd, "Correo", 3, exitosa=False, detalle="No se pudo enviar el correo")
    _, servicios = ver(cliente, entrar)
    assert servicios["Correo"]["estado"] == "Con fallas"


def test_avisa_una_vez_por_dia_y_servicio(bd):
    cargar(bd, "Lugares", 5, exitosa=False, detalle="No se pudo conectar")
    controlador = ControladorServicios()
    ahora = datetime.now()
    assert controlador.avisar(ahora) == {"avisos_de_servicios": 1}
    assert controlador.avisar(ahora + timedelta(minutes=10)) == {"avisos_de_servicios": 0}
    aviso = bd("SELECT titulo, mensaje, destino FROM NOTIFICACIONES WHERE destino LIKE %s", ("admin:servicios:%",))
    assert len(aviso) == 1 and aviso[0]["titulo"] == "Falla en lugares"
    assert "OpenTripMap" in aviso[0]["mensaje"] and "No se pudo conectar" in aviso[0]["mensaje"]


def test_percentil():
    assert percentil([], 0.95) is None
    assert percentil(list(range(1, 101)), 0.95) == 95