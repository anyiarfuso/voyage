import json
import zipfile
from io import BytesIO

from openpyxl import load_workbook

from tests.test_canjes import con_promocion

CUIT = "30-51234567-7"


def canjear(bd, mail, id_promocion, codigo):
    bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
       "SELECT %s, 'Utilizado', NOW(), %s, %s, id_usuario FROM USUARIOS WHERE mail = %s", (codigo, CUIT, id_promocion, mail))


def test_pide_la_contrasenia(cliente, entrar):
    assert cliente.post("/mis-datos", json={"contrasenia": "Prueba123"}).status_code == 401
    respuesta = cliente.post("/mis-datos", headers=entrar("ana@voyage.test"), json={"contrasenia": "Otra1234"})
    assert respuesta.status_code == 400 and respuesta.json()["detail"]["codigo"] == "contrasenia"


def test_descarga_todos_los_datos_propios_y_ninguno_ajeno(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    canjear(bd, "ana@voyage.test", id_promocion, "MIO-1")
    canjear(bd, "pedro@voyage.test", id_promocion, "AJENO-1")
    respuesta = cliente.post("/mis-datos", headers=entrar("ana@voyage.test"), json={"contrasenia": "Prueba123"})
    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"] == "application/zip"
    assert respuesta.headers["cache-control"] == "no-store"
    assert 'filename="mis-datos-voyage-' in respuesta.headers["content-disposition"]
    archivo = zipfile.ZipFile(BytesIO(respuesta.content))
    assert sorted(archivo.namelist()) == ["LEEME.txt", "mis-datos.json", "mis-datos.xlsx"]
    datos = json.loads(archivo.read("mis-datos.json"))
    assert datos["titular"]["correo"] == "ana@voyage.test"
    assert datos["personales"][0]["Correo"] == "ana@voyage.test"
    assert [c["Código"] for c in datos["canjes"]] == ["MIO-1"]
    assert len(datos["preferencias"]) > 0
    texto = archivo.read("mis-datos.json").decode("utf-8")
    assert "$2b$" not in texto and "AJENO-1" not in texto and "pedro@voyage.test" not in texto
    assert "Ley 25.326" in archivo.read("LEEME.txt").decode("utf-8")
    libro = load_workbook(BytesIO(archivo.read("mis-datos.xlsx")))
    assert libro["Datos personales"]["A1"].value == "Nombre completo"
    assert libro["Canjes de promociones"]["D2"].value == "MIO-1"
    assert "Canjes" in libro["Canjes de promociones"].tables


def test_los_comercios_tambien_pueden_descargar(cliente, entrar, bd):
    comercio, _ = con_promocion(cliente, entrar, bd)
    archivo = zipfile.ZipFile(BytesIO(cliente.post("/mis-datos", headers=comercio, json={"contrasenia": "Prueba123"}).content))
    datos = json.loads(archivo.read("mis-datos.json"))
    assert datos["comercios"][0]["CUIT"] == CUIT