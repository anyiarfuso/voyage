import time
from datetime import datetime, timedelta

from tests.conftest import token_del_correo


def pedir_enlace(cliente, correos, mail="pedro@voyage.test"):
    cliente.post("/recuperacion", json={"mail": mail})
    return token_del_correo(correos[-1])


def test_recuperacion_completa(cliente, correos):
    token = pedir_enlace(cliente, correos)
    assert cliente.post("/recuperacion/verificar", json={"token": token}).status_code == 200
    respuesta = cliente.post("/recuperacion/nueva", json={"token": token, "contrasenia": "Nueva1234", "repeticion_contrasenia": "Nueva1234"})
    assert respuesta.status_code == 200
    assert cliente.post("/sesion", json={"mail": "pedro@voyage.test", "contrasenia": "Nueva1234"}).status_code == 200
    assert cliente.post("/sesion", json={"mail": "pedro@voyage.test", "contrasenia": "Prueba123"}).status_code == 401


def test_2a_mail_inexistente_mismo_mensaje_sin_correo(cliente, correos):
    existente = cliente.post("/recuperacion", json={"mail": "pedro@voyage.test"})
    inexistente = cliente.post("/recuperacion", json={"mail": "nadie@voyage.test"})
    assert existente.json()["mensaje"] == inexistente.json()["mensaje"]
    assert len(correos) == 1


def test_2b_reenviar_anula_el_enlace_anterior(cliente, correos):
    viejo = pedir_enlace(cliente, correos)
    nuevo = pedir_enlace(cliente, correos)
    assert cliente.post("/recuperacion/verificar", json={"token": viejo}).status_code == 410
    assert cliente.post("/recuperacion/verificar", json={"token": nuevo}).status_code == 200


def test_3a_enlace_usado_o_vencido(cliente, correos, bd):
    token = pedir_enlace(cliente, correos)
    cliente.post("/recuperacion/nueva", json={"token": token, "contrasenia": "Nueva1234", "repeticion_contrasenia": "Nueva1234"})
    assert cliente.post("/recuperacion/verificar", json={"token": token}).json()["detail"]["codigo"] == "3.a"
    token = pedir_enlace(cliente, correos)
    bd("UPDATE USUARIOS SET vencimiento_token = %s WHERE mail = 'pedro@voyage.test'", (datetime.now() - timedelta(minutes=1),))
    assert cliente.post("/recuperacion/verificar", json={"token": token}).json()["detail"]["codigo"] == "3.a"


def test_4a_y_4b_validaciones(cliente, correos):
    token = pedir_enlace(cliente, correos)
    debil = cliente.post("/recuperacion/nueva", json={"token": token, "contrasenia": "abc", "repeticion_contrasenia": "abc"})
    assert debil.json()["detail"]["codigo"] == "4.a"
    distintas = cliente.post("/recuperacion/nueva", json={"token": token, "contrasenia": "Nueva1234", "repeticion_contrasenia": "Otra1234"})
    assert distintas.json()["detail"]["codigo"] == "4.b"


def test_el_token_se_guarda_con_hash(cliente, correos, bd):
    token = pedir_enlace(cliente, correos)
    guardado = bd("SELECT token_verificacion FROM USUARIOS WHERE mail = 'pedro@voyage.test'")[0]["token_verificacion"]
    assert guardado != token
    assert cliente.post("/recuperacion/verificar", json={"token": guardado}).status_code == 410


def test_recuperar_cierra_las_sesiones_abiertas(cliente, correos, entrar):
    cabecera = entrar("pedro@voyage.test")
    time.sleep(1.1)
    token = pedir_enlace(cliente, correos)
    cliente.post("/recuperacion/nueva", json={"token": token, "contrasenia": "Nueva1234", "repeticion_contrasenia": "Nueva1234"})
    assert cliente.get("/cuenta/datos-personales", headers=cabecera).status_code == 401