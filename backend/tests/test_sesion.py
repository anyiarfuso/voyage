from app import config


def test_ingreso_correcto_de_viajero_con_preferencias(cliente):
    respuesta = cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Prueba123"})
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["rol"] == "Viajero"
    assert datos["pantalla"] == "planificacion"
    assert datos["token_sesion"]


def test_viajero_sin_preferencias_va_a_preferencias(cliente):
    respuesta = cliente.post("/sesion", json={"mail": "victor@voyage.test", "contrasenia": "Prueba123"})
    assert respuesta.json()["pantalla"] == "preferencias"


def test_pantalla_segun_rol(cliente):
    comercio = cliente.post("/sesion", json={"mail": "carla@voyage.test", "contrasenia": "Prueba123"})
    administrador = cliente.post("/sesion", json={"mail": "andres@voyage.test", "contrasenia": "Prueba123"})
    assert comercio.json()["rol"] == "Comercio"
    assert administrador.json()["pantalla"] == "panel_administracion"


def test_1a_contrasenia_incorrecta(cliente):
    respuesta = cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Mala1234"})
    assert respuesta.status_code == 401
    assert respuesta.json()["detail"]["codigo"] == "1.a"
    assert respuesta.json()["detail"]["mensaje"] == "Correo o contraseña incorrectos"


def test_1a_mail_inexistente_y_cuenta_eliminada_dan_el_mismo_mensaje(cliente):
    inexistente = cliente.post("/sesion", json={"mail": "nadie@voyage.test", "contrasenia": "Prueba123"})
    eliminada = cliente.post("/sesion", json={"mail": "elena@voyage.test", "contrasenia": "Prueba123"})
    assert inexistente.json()["detail"] == eliminada.json()["detail"]
    assert inexistente.json()["detail"]["codigo"] == "1.a"


def test_1b_cuenta_pendiente_de_verificacion(cliente):
    respuesta = cliente.post("/sesion", json={"mail": "paula@voyage.test", "contrasenia": "Prueba123"})
    assert respuesta.status_code == 403
    assert respuesta.json()["detail"]["codigo"] == "1.b"


def test_1c_cuenta_suspendida(cliente):
    respuesta = cliente.post("/sesion", json={"mail": "sergio@voyage.test", "contrasenia": "Prueba123"})
    assert respuesta.status_code == 403
    assert respuesta.json()["detail"]["codigo"] == "1.c"
    assert respuesta.json()["detail"]["contacto_soporte"]


def test_1d_bloqueo_tras_5_intentos_fallidos(cliente):
    for _ in range(5):
        assert cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Mala1234"}).status_code == 401
    respuesta = cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Prueba123"})
    assert respuesta.status_code == 429
    assert respuesta.json()["detail"]["codigo"] == "1.d"


def test_el_bloqueo_no_afecta_a_otra_cuenta(cliente):
    for _ in range(5):
        cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Mala1234"})
    assert cliente.post("/sesion", json={"mail": "pedro@voyage.test", "contrasenia": "Prueba123"}).status_code == 200


def test_ingreso_correcto_reinicia_el_contador(cliente):
    for _ in range(4):
        cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Mala1234"})
    assert cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Prueba123"}).status_code == 200
    for _ in range(4):
        cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Mala1234"})
    assert cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Prueba123"}).status_code == 200


def test_log_de_accesos_sin_contrasenias(cliente):
    cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Prueba123"})
    cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Secreta999"})
    with open(config.ARCHIVO_LOG_ACCESOS, encoding="utf-8") as archivo:
        log = archivo.read()
    assert "EXITOSO | ana@voyage.test" in log
    assert "FALLIDO 1.a | ana@voyage.test" in log
    assert "Prueba123" not in log and "Secreta999" not in log


def test_sin_token_o_con_token_falso_no_entra(cliente):
    assert cliente.get("/cuenta/datos-personales").status_code == 401
    assert cliente.get("/cuenta/datos-personales", headers={"Authorization": "Bearer falso"}).status_code == 401


def test_token_de_cuenta_suspendida_deja_de_servir(cliente, entrar, bd):
    cabecera = entrar("ana@voyage.test")
    assert cliente.get("/cuenta/datos-personales", headers=cabecera).status_code == 200
    bd("UPDATE USUARIOS SET estado_usuario = 'Suspendido' WHERE mail = 'ana@voyage.test'")
    assert cliente.get("/cuenta/datos-personales", headers=cabecera).status_code == 401


def test_rol_incorrecto_da_403(cliente, entrar):
    assert cliente.get("/preferencias", headers=entrar("carla@voyage.test")).status_code == 403


def test_cabeceras_de_seguridad(cliente, entrar):
    respuesta = cliente.get("/cuenta/datos-personales", headers=entrar("ana@voyage.test"))
    assert respuesta.headers["x-frame-options"] == "DENY"
    assert respuesta.headers["x-content-type-options"] == "nosniff"
    assert respuesta.headers["cache-control"] == "no-store"