import io
import os
import time

from PIL import Image

from app import config

DATOS = {"nombre_completo": "Ana Básica", "mail": "ana@voyage.test", "dni": "30123456", "telefono": "3415551234", "telefono_emergencia": None}


def foto_con_gps():
    imagen = Image.new("RGB", (40, 20), (200, 0, 0))
    exif = Image.Exif()
    exif[0x010F] = "Samsung"
    gps = exif.get_ifd(0x8825)
    gps[1] = "S"
    gps[2] = (32.0, 57.0, 0.0)
    salida = io.BytesIO()
    imagen.save(salida, "JPEG", exif=exif.tobytes())
    return salida.getvalue()


def test_ver_y_modificar_datos_personales(cliente, entrar):
    cabecera = entrar("ana@voyage.test")
    assert cliente.get("/cuenta/datos-personales", headers=cabecera).json()["mail"] == "ana@voyage.test"
    respuesta = cliente.put("/cuenta/datos-personales", headers=cabecera, json={**DATOS, "dni": "30.123.456"})
    assert respuesta.status_code == 200
    assert respuesta.json()["datos_personales"]["dni"] == "30123456"
    assert "contrasenia" not in respuesta.json()["datos_personales"]


def test_2c_formatos_invalidos(cliente, entrar):
    respuesta = cliente.put("/cuenta/datos-personales", headers=entrar("ana@voyage.test"), json={**DATOS, "dni": "12", "telefono": "abc"})
    assert respuesta.json()["detail"]["codigo"] == "2.c"
    assert respuesta.json()["detail"]["opciones"] == ["DNI", "Teléfono"]


def test_2b1a_mail_de_otra_cuenta(cliente, entrar):
    respuesta = cliente.put("/cuenta/datos-personales", headers=entrar("ana@voyage.test"), json={**DATOS, "mail": "pedro@voyage.test"})
    assert respuesta.status_code == 409


def test_cambio_de_mail_avisa_al_mail_anterior(cliente, entrar, correos):
    cliente.put("/cuenta/datos-personales", headers=entrar("ana@voyage.test"), json={**DATOS, "mail": "ana.nueva@voyage.test"})
    assert correos[-1]["mail"] == "ana@voyage.test"


def test_cambiar_contrasenia(cliente, entrar):
    respuesta = cliente.post("/cuenta/contrasenia", headers=entrar("ana@voyage.test"),
                             json={"contrasenia_actual": "Prueba123", "contrasenia": "Nueva1234", "repeticion_contrasenia": "Nueva1234"})
    assert respuesta.status_code == 200
    assert cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Nueva1234"}).status_code == 200


def test_cambiar_contrasenia_flujos_alternativos(cliente, entrar):
    cabecera = entrar("ana@voyage.test")
    actual_mal = cliente.post("/cuenta/contrasenia", headers=cabecera, json={"contrasenia_actual": "Mala1234", "contrasenia": "Nueva1234", "repeticion_contrasenia": "Nueva1234"})
    debil = cliente.post("/cuenta/contrasenia", headers=cabecera, json={"contrasenia_actual": "Prueba123", "contrasenia": "abc", "repeticion_contrasenia": "abc"})
    distintas = cliente.post("/cuenta/contrasenia", headers=cabecera, json={"contrasenia_actual": "Prueba123", "contrasenia": "Nueva1234", "repeticion_contrasenia": "Otra1234"})
    assert actual_mal.json()["detail"]["codigo"] == "2.a"
    assert debil.json()["detail"]["codigo"] == "2.b"
    assert distintas.json()["detail"]["codigo"] == "2.c"


def test_cambiar_contrasenia_cierra_las_otras_sesiones(cliente, entrar):
    este_dispositivo = entrar("ana@voyage.test")
    otro_dispositivo = entrar("ana@voyage.test")
    time.sleep(1.1)
    respuesta = cliente.post("/cuenta/contrasenia", headers=este_dispositivo,
                             json={"contrasenia_actual": "Prueba123", "contrasenia": "Nueva1234", "repeticion_contrasenia": "Nueva1234"})
    nuevo = {"Authorization": "Bearer " + respuesta.json()["token_sesion"]}
    assert cliente.get("/cuenta/datos-personales", headers=otro_dispositivo).status_code == 401
    assert cliente.get("/cuenta/datos-personales", headers=este_dispositivo).status_code == 401
    assert cliente.get("/cuenta/datos-personales", headers=nuevo).status_code == 200


def test_foto_se_guarda_sin_gps_ni_datos_del_celular(cliente, entrar):
    respuesta = cliente.put("/cuenta/foto", headers=entrar("ana@voyage.test"), files={"foto": ("selfie.jpg", foto_con_gps(), "image/jpeg")})
    assert respuesta.status_code == 200
    ruta = os.path.join(config.CARPETA_FOTOS, os.path.basename(respuesta.json()["foto_perfil"]))
    guardada = Image.open(ruta)
    assert dict(guardada.getexif()) == {}
    with open(ruta, "rb") as archivo:
        assert b"Samsung" not in archivo.read()


def test_foto_falsa_es_rechazada(cliente, entrar):
    respuesta = cliente.put("/cuenta/foto", headers=entrar("ana@voyage.test"), files={"foto": ("x.jpg", b"<script>alert(1)</script>", "image/jpeg")})
    assert respuesta.status_code == 400
    assert respuesta.json()["detail"]["codigo"] == "2.c"


def test_quitar_foto_solo_la_pone_en_null(cliente, entrar, bd):
    cabecera = entrar("ana@voyage.test")
    cliente.put("/cuenta/foto", headers=cabecera, files={"foto": ("selfie.jpg", foto_con_gps(), "image/jpeg")})
    assert cliente.delete("/cuenta/foto", headers=cabecera).json()["foto_perfil"] is None
    assert bd("SELECT foto_perfil FROM USUARIOS WHERE mail = 'ana@voyage.test'")[0]["foto_perfil"] is None


def test_eliminar_cuenta_anonimiza_sin_borrar(cliente, entrar, bd):
    cabecera = entrar("ana@voyage.test")
    id_usuario = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test'")[0]["id_usuario"]
    assert cliente.get("/cuenta/eliminacion", headers=cabecera).json()["impedimentos"] == []
    assert cliente.post("/cuenta/eliminacion", headers=cabecera, json={"contrasenia": "Mala1234"}).json()["detail"]["codigo"] == "2.b"
    assert cliente.post("/cuenta/eliminacion", headers=cabecera, json={"contrasenia": "Prueba123"}).status_code == 200
    fila = bd("SELECT * FROM USUARIOS WHERE id_usuario = %s", (id_usuario,))[0]
    assert fila["nombre_completo"] == "Usuario eliminado"
    assert fila["mail"] == f"eliminado-{id_usuario}@voyage.invalid"
    assert fila["estado_usuario"] == "Eliminado"
    assert cliente.get("/cuenta/datos-personales", headers=cabecera).status_code == 401
    assert cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Prueba123"}).status_code == 401


def test_eliminar_cuenta_cancela_la_suscripcion(cliente, entrar, bd):
    cabecera = entrar("pedro@voyage.test")
    assert cliente.get("/cuenta/eliminacion", headers=cabecera).json()["suscripcion_activa"] is True
    cliente.post("/cuenta/eliminacion", headers=cabecera, json={"contrasenia": "Prueba123"})
    assert bd("SELECT estado_suscripcion FROM SUSCRIPCIONES s JOIN USUARIOS u ON u.id_usuario = s.id_usuario "
              "WHERE u.nombre_completo = 'Usuario eliminado'")[0]["estado_suscripcion"] == "Cancelada"


def test_el_administrador_no_puede_eliminar_su_cuenta(cliente, entrar):
    assert cliente.get("/cuenta/eliminacion", headers=entrar("andres@voyage.test")).status_code == 403