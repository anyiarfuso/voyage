import os
import re
import tempfile
from datetime import timedelta
from pathlib import Path

CARPETA_TEMPORAL = tempfile.mkdtemp()
os.environ["DB_NOMBRE"] = "voyage_test"
os.environ["SMTP_USUARIO"] = ""
os.environ["CARPETA_FOTOS"] = os.path.join(CARPETA_TEMPORAL, "fotos")
os.environ["CARPETA_ADJUNTOS"] = os.path.join(CARPETA_TEMPORAL, "adjuntos")
os.environ["ARCHIVO_LOG_ACCESOS"] = os.path.join(CARPETA_TEMPORAL, "accesos.log")
os.environ["CARPETA_RESPALDOS"] = os.path.join(CARPETA_TEMPORAL, "respaldos")
os.environ["LIMITE_PEDIDOS"] = "0"

import pymysql
import pytest
from fastapi.testclient import TestClient
from pymysql.constants import CLIENT

from app import config
from app.controladores import controlador_iniciar_sesion
from app.main import app
from app.servicios_externos.api_clima import ApiClima
from app.servicios_externos.servicio_correo import ServicioCorreo

CARPETA_DB = Path(__file__).resolve().parent.parent / "db"
CONTRASENIA = "Prueba123"


def conectar(base=None, varias=False):
    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PUERTO,
        user=config.DB_USUARIO,
        password=config.DB_CONTRASENIA,
        database=base,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        client_flag=CLIENT.MULTI_STATEMENTS if varias else 0,
        autocommit=True,
    )


def ejecutar_script(cursor, nombre):
    texto = (CARPETA_DB / nombre).read_text(encoding="utf-8")
    texto = texto.replace("CREATE DATABASE IF NOT EXISTS voyage ", "CREATE DATABASE IF NOT EXISTS voyage_test ")
    texto = texto.replace("USE voyage;", "USE voyage_test;")
    cursor.execute(texto)
    while cursor.nextset():
        pass


@pytest.fixture(scope="session")
def estructura():
    assert config.DB_NOMBRE == "voyage_test"
    conexion = conectar(varias=True)
    try:
        with conexion.cursor() as cursor:
            cursor.execute("DROP DATABASE IF EXISTS voyage_test")
            ejecutar_script(cursor, "schema.sql")
            cursor.execute(
                "SELECT table_name AS tabla FROM information_schema.tables "
                "WHERE table_schema = 'voyage_test' AND table_type = 'BASE TABLE'"
            )
            return [f["tabla"] for f in cursor.fetchall()]
    finally:
        conexion.close()


@pytest.fixture(autouse=True)
def base_de_prueba(estructura):
    conexion = conectar("voyage_test", varias=True)
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            for tabla in estructura:
                cursor.execute(f"DELETE FROM `{tabla}`")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
            ejecutar_script(cursor, "datos_prueba.sql")
    finally:
        conexion.close()
    controlador_iniciar_sesion.intentos_fallidos.clear()
    yield


@pytest.fixture(autouse=True)
def correos(monkeypatch):
    enviados = []
    monkeypatch.setattr(
        ServicioCorreo, "enviar",
        lambda self, mail, asunto, cuerpo: enviados.append({"mail": mail, "asunto": asunto, "cuerpo": cuerpo}),
    )
    return enviados

@pytest.fixture(autouse=True)
def clima(monkeypatch):
    pedidos = []

    def pronostico(self, latitud, longitud, zona_horaria, desde, hasta):
        pedidos.append((desde, hasta))
        dias = (hasta - desde).days + 1
        return [{"fecha": (desde + timedelta(days=i)).isoformat(), "codigo": 61, "maxima": 30.4, "minima": 18.2, "lluvia": 80}
                for i in range(dias)]

    monkeypatch.setattr(ApiClima, "pronostico", pronostico)
    return pedidos

@pytest.fixture
def cliente():
    return TestClient(app)


@pytest.fixture
def bd():
    def consultar(sql, parametros=()):
        conexion = conectar("voyage_test")
        try:
            with conexion.cursor() as cursor:
                cursor.execute(sql, parametros)
                return list(cursor.fetchall())
        finally:
            conexion.close()
    return consultar


@pytest.fixture
def entrar(cliente):
    def iniciar(mail, contrasenia=CONTRASENIA):
        respuesta = cliente.post("/sesion", json={"mail": mail, "contrasenia": contrasenia})
        assert respuesta.status_code == 200, respuesta.text
        return {"Authorization": "Bearer " + respuesta.json()["token_sesion"]}
    return iniciar


def token_del_correo(correo):
    return re.search(r"(?:verificar|recuperar)=([\w-]+)", correo["cuerpo"]).group(1)