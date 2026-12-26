import shutil
from datetime import datetime
from pathlib import Path

import pytest

from app import config
from app.controladores.controlador_respaldos import CONSERVAR, ControladorRespaldos
from tests.conftest import conectar


@pytest.fixture(autouse=True)
def carpeta_limpia():
    carpeta = Path(config.CARPETA_RESPALDOS)
    shutil.rmtree(carpeta, ignore_errors=True)
    yield carpeta
    shutil.rmtree(carpeta, ignore_errors=True)


def test_el_admin_hace_un_respaldo_que_se_puede_restaurar(cliente, entrar, bd, carpeta_limpia):
    assert cliente.post("/admin/respaldos").status_code == 401
    assert cliente.post("/admin/respaldos", headers=entrar("ana@voyage.test")).status_code == 403
    cabecera = entrar("andres@voyage.test")
    respuesta = cliente.post("/admin/respaldos", headers=cabecera)
    assert respuesta.status_code == 200, respuesta.text
    datos = respuesta.json()
    assert datos["ultimo"]["hace"] == "recién" and datos["al_dia"] and datos["tablas"] > 20
    archivos = list(carpeta_limpia.glob("voyage-*.sql"))
    assert len(archivos) == 1 and not list(carpeta_limpia.glob("*.parcial"))
    texto = archivos[0].read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS `USUARIOS`" in texto and "DROP TABLE" not in texto
    assert cliente.post("/admin/respaldos", headers=cabecera).status_code == 429

    conexion = conectar(varias=True)
    try:
        with conexion.cursor() as cursor:
            cursor.execute("DROP DATABASE IF EXISTS voyage_restaurado")
            cursor.execute("CREATE DATABASE voyage_restaurado")
            cursor.execute("USE voyage_restaurado")
            cursor.execute(texto)
            while cursor.nextset():
                pass
            for tabla in ("USUARIOS", "PROMOCIONES", "CANJES"):
                cursor.execute(f"SELECT COUNT(*) AS n FROM voyage_restaurado.`{tabla}`")
                restaurado = cursor.fetchone()["n"]
                assert restaurado == bd(f"SELECT COUNT(*) AS n FROM `{tabla}`")[0]["n"]
            cursor.execute("DROP DATABASE voyage_restaurado")
    finally:
        conexion.close()

    lista = cliente.get("/admin/respaldos", headers=cabecera).json()
    assert len(lista["respaldos"]) == 1 and lista["conservados"] == CONSERVAR


def test_conserva_solo_los_ultimos(carpeta_limpia):
    carpeta_limpia.mkdir(parents=True)
    for dia in range(1, 10):
        (carpeta_limpia / f"voyage-2026-12-{dia:02d}_03-00-00.sql").write_text("-- viejo")
    (carpeta_limpia / "notas.txt").write_text("no tocar")
    ControladorRespaldos().limpiar()
    quedan = sorted(a.name for a in carpeta_limpia.glob("voyage-*.sql"))
    assert len(quedan) == CONSERVAR and quedan[0] == "voyage-2026-12-03_03-00-00.sql"
    assert (carpeta_limpia / "notas.txt").exists()


def test_respaldo_automatico_una_vez_por_dia(carpeta_limpia):
    controlador = ControladorRespaldos()
    ahora = datetime(2026, 12, 20, 4, 0)
    assert controlador.automatico(ahora) == {"respaldos_hechos": 1}
    assert controlador.automatico(ahora.replace(hour=9)) == {"respaldos_hechos": 0}
    assert len(controlador.archivos()) == 1


def test_avisa_a_los_admins_si_falla(carpeta_limpia, bd, monkeypatch):
    controlador = ControladorRespaldos()

    def fallar(escribir):
        escribir("-- a medias")
        raise RuntimeError("sin conexión")

    monkeypatch.setattr(controlador.dao, "volcar", fallar)
    assert controlador.automatico(datetime.now()) == {"respaldos_hechos": 0, "respaldos_fallidos": 1}
    assert controlador.archivos() == [] and not list(carpeta_limpia.glob("*.parcial"))
    avisos = bd("SELECT titulo, destino FROM NOTIFICACIONES WHERE titulo = 'Falló el respaldo de la base'")
    assert avisos and avisos[0]["destino"].startswith("admin:servicios:Respaldo")



def test_la_huella_detecta_cambios(cliente, entrar, carpeta_limpia):
    cabecera = entrar("andres@voyage.test")
    datos = cliente.post("/admin/respaldos", headers=cabecera).json()
    assert datos["respaldos"][0]["integridad"] == "Íntegro" and datos["modificados"] == 0
    archivo = next(carpeta_limpia.glob("voyage-*.sql"))
    huella = archivo.with_name(archivo.name + ".sha256")
    assert huella.read_text(encoding="utf-8").split()[1] == archivo.name
    with open(archivo, "a", encoding="utf-8") as salida:
        salida.write("-- cambio\n")
    datos = cliente.get("/admin/respaldos", headers=cabecera).json()
    assert datos["respaldos"][0]["integridad"] == "Modificado" and datos["modificados"] == 1
    huella.unlink()
    assert cliente.get("/admin/respaldos", headers=cabecera).json()["respaldos"][0]["integridad"] == "Sin huella"


def test_al_limpiar_borra_tambien_las_huellas(carpeta_limpia):
    carpeta_limpia.mkdir(parents=True)
    for dia in range(1, 10):
        (carpeta_limpia / f"voyage-2026-12-{dia:02d}_03-00-00.sql").write_text("-- viejo")
        (carpeta_limpia / f"voyage-2026-12-{dia:02d}_03-00-00.sql.sha256").write_text("x")
    ControladorRespaldos().limpiar()
    assert len(list(carpeta_limpia.glob("*.sha256"))) == CONSERVAR