from datetime import datetime, timedelta
from pathlib import Path

import pytest

from app import config
from app.controladores.controlador_sospechosas import ControladorSospechosas
from tests.test_canjes import con_promocion, promo

CUIT = "30-51234567-7"


def titulos(datos):
    return [a["titulo"] for a in datos["alertas"]]


def test_solo_lo_ve_el_admin_y_valida_el_periodo(cliente, entrar):
    assert cliente.get("/admin/sospechosas").status_code == 401
    assert cliente.get("/admin/sospechosas", headers=entrar("ana@voyage.test")).status_code == 403
    admin = entrar("andres@voyage.test")
    datos = cliente.get("/admin/sospechosas", headers=admin, params={"periodo": "7d"}).json()
    assert datos["ventana"] == "los últimos 7 días" and datos["resumen"]["total"] == len(datos["alertas"])
    assert cliente.get("/admin/sospechosas", headers=admin, params={"periodo": "1a"}).status_code == 422


def test_varias_cuentas_nuevas_desde_la_misma_conexion(cliente, entrar, bd):
    for mail in ("ana", "pedro", "sofia", "paula"):
        bd("INSERT INTO DISPOSITIVOS_CONOCIDOS (id_usuario, huella, descripcion, ip, primera_vez, ultima_vez) "
           "SELECT id_usuario, SHA2(%s, 256), 'Chrome en Windows', '181.20.30.40', NOW(), NOW() FROM USUARIOS WHERE mail = %s",
           (mail, f"{mail}@voyage.test"))
    bd("INSERT INTO DISPOSITIVOS_CONOCIDOS (id_usuario, huella, descripcion, ip, primera_vez, ultima_vez) "
       "SELECT id_usuario, SHA2('local', 256), 'Chrome en Windows', '127.0.0.1', NOW(), NOW() FROM USUARIOS WHERE mail = 'sergio@voyage.test'")
    datos = cliente.get("/admin/sospechosas", headers=entrar("andres@voyage.test")).json()
    conexion = next(a for a in datos["alertas"] if a["titulo"] == "Varias cuentas nuevas desde la misma conexión")
    assert conexion["gravedad"] == "Media" and "181.20.30.x" in conexion["detalle"] and len(conexion["evidencia"]) == 4
    assert "181.20.30.40" not in str(datos)


def test_muchos_canjes_de_la_misma_promocion(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    for i in range(5):
        bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
           "SELECT %s, 'Utilizado', NOW() - INTERVAL %s MINUTE, %s, %s, id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test'",
           (f"SOSP-{i}", i * 30, CUIT, id_promocion))
    datos = cliente.get("/admin/sospechosas", headers=entrar("andres@voyage.test")).json()
    promo_repetida = next(a for a in datos["alertas"] if a["titulo"] == "Muchos canjes de la misma promoción")
    assert "ana@voyage.test" in promo_repetida["detalle"] and len(promo_repetida["evidencia"]) == 5


def test_canjes_en_varios_comercios_en_una_hora(monkeypatch):
    ahora = datetime(2026, 12, 20, 21, 0)
    canjes = [
        {"id_usuario": 7, "mail": "x@voyage.test", "nombre_completo": "Equis", "fecha": ahora - timedelta(minutes=m), "cuit": cuit,
         "razon_social": f"Local {cuit}", "id_promocion": 1, "titulo_promo": "Promo"}
        for m, cuit in ((50, "A"), (30, "B"), (5, "C"))
    ]
    controlador = ControladorSospechosas()
    monkeypatch.setattr(controlador.dao, "canjes", lambda desde: sorted(canjes, key=lambda k: k["fecha"]))
    alertas = controlador.canjes_raros(ahora - timedelta(days=1), "las últimas 24 horas")
    assert alertas[0]["gravedad"] == "Alta" and "3 comercios distintos" in alertas[0]["detalle"]
    canjes[0]["fecha"] = ahora - timedelta(hours=3)
    assert controlador.canjes_raros(ahora - timedelta(days=1), "las últimas 24 horas") == []


@pytest.fixture
def log_limpio():
    archivo = Path(config.ARCHIVO_LOG_ACCESOS)
    antes = archivo.read_text(encoding="utf-8") if archivo.exists() else ""
    yield archivo
    archivo.write_text(antes, encoding="utf-8")


def test_alguien_probo_contrasenias_en_varias_cuentas(cliente, entrar, bd, log_limpio):
    ahora = datetime.now()
    with open(log_limpio, "a", encoding="utf-8") as log:
        for i in range(6):
            log.write(f"{ahora:%Y-%m-%d %H:%M:%S} | FALLIDO 1.a | victima{i}@voyage.test | 200.50.60.70\n")
        for _ in range(10):
            log.write(f"{ahora:%Y-%m-%d %H:%M:%S} | FALLIDO 1.a | paula@voyage.test | 190.1.2.3\n")
        log.write(f"{(ahora - timedelta(days=3)):%Y-%m-%d %H:%M:%S} | FALLIDO 1.a | vieja@voyage.test | 200.50.60.70\n")
        log.write("línea rota\n")
    datos = cliente.get("/admin/sospechosas", headers=entrar("andres@voyage.test")).json()
    probadas = next(a for a in datos["alertas"] if a["titulo"] == "Alguien probó contraseñas en varias cuentas")
    assert probadas["gravedad"] == "Alta" and "200.50.60.x" in probadas["detalle"] and len(probadas["evidencia"]) == 6
    assert "vieja@voyage.test" not in probadas["evidencia"]
    assert datos["alertas"][0]["gravedad"] == "Alta"
    assert "Muchos intentos fallidos en una cuenta" in titulos(datos)
    assert ControladorSospechosas().avisar(ahora)["avisos_sospechosos"] == 1
    assert ControladorSospechosas().avisar(ahora)["avisos_sospechosos"] == 0
    avisos = bd("SELECT destino FROM NOTIFICACIONES WHERE titulo = 'Actividad sospechosa'")
    assert avisos[0]["destino"] == "admin:sospechosas"


def test_un_viajero_reporto_muchas_promociones(cliente, entrar, bd):
    comercio, primera = con_promocion(cliente, entrar, bd)
    promos = [primera] + [cliente.post("/comercios/promociones", headers=comercio, json=promo(titulo_promo=f"Promo {i}")).json()["id_promocion"]
                          for i in range(4)]
    for id_promocion in promos:
        bd("INSERT INTO REPORTES_PROMOCION (fecha, estado, motivo, cuit, id_promocion, id_usuario) "
           "SELECT NOW(), 'Pendiente', 'Información falsa', %s, %s, id_usuario FROM USUARIOS WHERE mail = 'pedro@voyage.test'",
           (CUIT, id_promocion))
    datos = cliente.get("/admin/sospechosas", headers=entrar("andres@voyage.test")).json()
    assert "Un viajero reportó muchas promociones" in titulos(datos)