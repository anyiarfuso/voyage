from datetime import datetime, timedelta

from tests.conftest import token_del_correo

NUEVO = {"nombre_completo": "Nueva Prueba", "mail": "nueva@voyage.test", "contrasenia": "Prueba123", "acepta_terminos": True}


def test_registro_y_verificacion(cliente, correos, bd):
    respuesta = cliente.post("/registro", json=NUEVO)
    assert respuesta.status_code == 200
    assert bd("SELECT estado_usuario FROM USUARIOS WHERE mail = 'nueva@voyage.test'")[0]["estado_usuario"] == "Pendiente de verificación"
    verificacion = cliente.post("/registro/verificar", json={"token": token_del_correo(correos[-1])})
    assert verificacion.status_code == 200
    assert verificacion.json()["pantalla"] == "preferencias"
    assert bd("SELECT estado_usuario FROM USUARIOS WHERE mail = 'nueva@voyage.test'")[0]["estado_usuario"] == "Activo"
    assert cliente.post("/sesion", json={"mail": "nueva@voyage.test", "contrasenia": "Prueba123"}).status_code == 200


def test_el_enlace_es_de_un_solo_uso(cliente, correos):
    cliente.post("/registro", json=NUEVO)
    token = token_del_correo(correos[-1])
    assert cliente.post("/registro/verificar", json={"token": token}).status_code == 200
    assert cliente.post("/registro/verificar", json={"token": token}).status_code == 404


def test_el_token_se_guarda_con_hash(cliente, correos, bd):
    cliente.post("/registro", json=NUEVO)
    token = token_del_correo(correos[-1])
    guardado = bd("SELECT token_verificacion FROM USUARIOS WHERE mail = 'nueva@voyage.test'")[0]["token_verificacion"]
    assert guardado != token
    assert len(guardado) == 64
    assert cliente.post("/registro/verificar", json={"token": guardado}).status_code == 404


def test_4a_enlace_vencido_reenvia_otro(cliente, correos, bd):
    cliente.post("/registro", json=NUEVO)
    token = token_del_correo(correos[-1])
    bd("UPDATE USUARIOS SET vencimiento_token = %s WHERE mail = 'nueva@voyage.test'", (datetime.now() - timedelta(hours=1),))
    respuesta = cliente.post("/registro/verificar", json={"token": token})
    assert respuesta.status_code == 410
    assert len(correos) == 2
    assert cliente.post("/registro/verificar", json={"token": token_del_correo(correos[-1])}).status_code == 200


def test_1a_formato_de_mail_y_contrasenia_debil(cliente):
    assert cliente.post("/registro", json={**NUEVO, "mail": "sin-arroba"}).json()["detail"]["codigo"] == "1.a"
    assert cliente.post("/registro", json={**NUEVO, "contrasenia": "debil"}).json()["detail"]["codigo"] == "1.a"


def test_1b_mail_ya_registrado(cliente):
    respuesta = cliente.post("/registro", json={**NUEVO, "mail": "ANA@voyage.test"})
    assert respuesta.status_code == 409
    assert respuesta.json()["detail"]["codigo"] == "1.b"


def test_1c_sin_aceptar_terminos(cliente, bd):
    respuesta = cliente.post("/registro", json={**NUEVO, "acepta_terminos": False})
    assert respuesta.json()["detail"]["codigo"] == "1.c"
    assert bd("SELECT * FROM USUARIOS WHERE mail = 'nueva@voyage.test'") == []