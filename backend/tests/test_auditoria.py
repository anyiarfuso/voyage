import shutil
from pathlib import Path

import pytest

from app import config
from app.controladores.controlador_auditoria import ControladorAuditoria
from tests.test_comercios import CUIT
from tests.test_solicitudes import pedir_alta

ANDRES = "andres@voyage.test"


@pytest.fixture(autouse=True)
def sin_respaldos():
    shutil.rmtree(Path(config.CARPETA_RESPALDOS), ignore_errors=True)
    yield
    shutil.rmtree(Path(config.CARPETA_RESPALDOS), ignore_errors=True)


def registros(cliente, cabecera, **filtros):
    respuesta = cliente.get("/admin/auditoria", headers=cabecera, params=filtros)
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def test_solo_el_administrador_ve_el_registro(cliente, entrar):
    assert cliente.get("/admin/auditoria").status_code == 401
    assert cliente.get("/admin/auditoria", headers=entrar("ana@voyage.test")).status_code == 403
    assert cliente.get("/admin/auditoria", headers=entrar("carla@voyage.test")).status_code == 403


def test_registra_el_inicio_de_sesion_del_admin_y_no_el_de_otros(cliente, entrar, bd):
    entrar("ana@voyage.test")
    entrar("carla@voyage.test")
    cliente.post("/sesion", json={"mail": ANDRES, "contrasenia": "mal"})
    cabecera = entrar(ANDRES)
    datos = registros(cliente, cabecera)
    assert datos["total"] == 1
    fila = datos["registros"][0]
    assert fila["categoria"] == "Accesos"
    assert fila["detalle"].startswith("Inició sesión desde")
    assert fila["administrador"] == "Andrés Administrador"


def test_el_login_sigue_devolviendo_el_token(cliente):
    respuesta = cliente.post("/sesion", json={"mail": ANDRES, "contrasenia": "Prueba123"})
    assert respuesta.status_code == 200
    assert respuesta.json()["token_sesion"]
    assert respuesta.headers["x-frame-options"] == "DENY"


def test_registra_aprobar_un_alta_con_el_nombre_del_comercio(cliente, entrar, bd):
    pedir_alta(cliente, entrar, bd)
    cabecera = entrar(ANDRES)
    assert cliente.post(f"/admin/solicitudes/{CUIT}/aprobar", headers=cabecera).status_code == 200
    assert cliente.post(f"/admin/solicitudes/{CUIT}/aprobar", headers=cabecera).status_code == 409
    datos = registros(cliente, cabecera, categoria="Solicitudes")
    assert [r["detalle"] for r in datos["registros"]] == [f"Aprobó el alta de El Cairo S.A. (CUIT {CUIT})"]


def test_registra_respaldos_y_descargas(cliente, entrar):
    cabecera = entrar(ANDRES)
    assert cliente.post("/admin/respaldos", headers=cabecera).status_code == 200
    assert cliente.get("/admin/panel/excel", headers=cabecera).status_code == 200
    detalles = [r["detalle"] for r in registros(cliente, cabecera)["registros"]]
    assert "Hizo un respaldo manual de la base" in detalles
    assert "Descargó el Excel del panel" in detalles
    assert len(registros(cliente, cabecera, categoria="Descargas")["registros"]) == 1


def test_no_registra_lo_que_hacen_viajeros_ni_comercios(cliente, entrar, bd):
    cliente.post("/sesion/cerrar", headers=entrar("ana@voyage.test"))
    cliente.post("/sesion/cerrar", headers=entrar("carla@voyage.test"))
    assert bd("SELECT COUNT(*) AS n FROM AUDITORIA_ADMIN")[0]["n"] == 0


def test_filtros_invalidos(cliente, entrar):
    cabecera = entrar(ANDRES)
    assert cliente.get("/admin/auditoria", headers=cabecera, params={"periodo": "1a"}).status_code == 400
    assert cliente.get("/admin/auditoria", headers=cabecera, params={"categoria": "Otra"}).status_code == 400
    assert cliente.get("/admin/auditoria", headers=cabecera, params={"administrador": 99999}).status_code == 400
    assert cliente.get("/admin/auditoria", headers=cabecera, params={"pagina": 0}).status_code == 422


def test_detecta_si_alguien_modifica_el_registro(cliente, entrar, bd):
    cabecera = entrar(ANDRES)
    cliente.post("/admin/respaldos", headers=cabecera)
    cliente.get("/admin/panel/excel", headers=cabecera)
    datos = registros(cliente, cabecera)
    assert datos["integro"] is True
    assert datos["cantidad"] == 3
    bd("UPDATE AUDITORIA_ADMIN SET detalle = 'Nada raro' WHERE categoria = 'Respaldos'")
    datos = registros(cliente, cabecera)
    assert datos["integro"] is False
    assert datos["alterado_desde"]


def test_detecta_si_borran_un_registro_del_medio(cliente, entrar, bd):
    cabecera = entrar(ANDRES)
    cliente.post("/admin/respaldos", headers=cabecera)
    cliente.get("/admin/panel/excel", headers=cabecera)
    assert bd("SELECT COUNT(*) AS n FROM AUDITORIA_ADMIN WHERE categoria = 'Respaldos'")[0]["n"] == 1
    bd("DELETE FROM AUDITORIA_ADMIN WHERE categoria = 'Respaldos'")
    assert ControladorAuditoria().verificar()["integro"] is False


def test_paginado(cliente, entrar, bd):
    cabecera = entrar(ANDRES)
    for _ in range(30):
        cliente.get("/admin/mapa/excel", headers=cabecera)
    pagina2 = registros(cliente, cabecera, pagina=2)
    assert pagina2["total"] == 31
    assert pagina2["paginas"] == 2
    assert len(pagina2["registros"]) == 6


def test_si_todavia_no_crearon_las_tablas_todo_sigue_andando(cliente, entrar, bd):
    bd("RENAME TABLE AUDITORIA_ADMIN TO AUDITORIA_ADMIN_X, AVISOS_MANTENIMIENTO TO AVISOS_MANTENIMIENTO_X")
    try:
        cabecera = entrar(ANDRES)
        assert cliente.get("/admin/panel/excel", headers=cabecera).status_code == 200
        assert cliente.get("/mantenimiento").json() == {"aviso": None}
        datos = registros(cliente, cabecera)
        assert datos["total"] == 0
        assert datos["integro"] is True
    finally:
        bd("RENAME TABLE AUDITORIA_ADMIN_X TO AUDITORIA_ADMIN, AVISOS_MANTENIMIENTO_X TO AVISOS_MANTENIMIENTO")