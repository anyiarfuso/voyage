from app.dominio.sesion import Sesion


def entrar_desde(cliente, navegador):
    respuesta = cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Prueba123"},
                             headers={"User-Agent": navegador})
    assert respuesta.status_code == 200, respuesta.text
    return {"Authorization": "Bearer " + respuesta.json()["token_sesion"], "User-Agent": navegador}


CHROME = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
FIREFOX = "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0"
CELULAR = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36"


def test_lista_las_sesiones_abiertas(cliente):
    compu = entrar_desde(cliente, CHROME)
    celular = entrar_desde(cliente, CELULAR)
    assert cliente.get("/sesion/abiertas", headers=celular).status_code == 200
    datos = cliente.get("/sesion/abiertas", headers=compu).json()
    assert datos["otras"] == 1 and len(datos["sesiones"]) == 2
    actual, otra = datos["sesiones"]
    assert actual["actual"] and actual["dispositivo"] == "Chrome en Windows"
    assert not otra["actual"] and otra["dispositivo"] == "Chrome en Android"
    assert actual["ip"].endswith(".x") or actual["ip"] in ("desconocida", "testclient")
    assert actual["inicio"].endswith("Z")
    assert cliente.get("/sesion/abiertas").status_code == 401


def test_cerrar_una_sesion_la_invalida(cliente):
    compu = entrar_desde(cliente, CHROME)
    celular = entrar_desde(cliente, CELULAR)
    cliente.get("/sesion/abiertas", headers=celular)
    otra = next(s for s in cliente.get("/sesion/abiertas", headers=compu).json()["sesiones"] if not s["actual"])
    respuesta = cliente.post(f"/sesion/abiertas/{otra['id_sesion']}/cerrar", headers=compu)
    assert respuesta.status_code == 200 and respuesta.json()["otras"] == 0
    assert cliente.get("/sesion/abiertas", headers=celular).status_code == 401
    assert cliente.post(f"/sesion/abiertas/{otra['id_sesion']}/cerrar", headers=compu).status_code == 404
    actual = cliente.get("/sesion/abiertas", headers=compu).json()["sesiones"][0]
    assert cliente.post(f"/sesion/abiertas/{actual['id_sesion']}/cerrar", headers=compu).status_code == 409


def test_cerrar_las_demas_incluye_las_que_todavia_no_se_usaron(cliente):
    compu = entrar_desde(cliente, CHROME)
    celular = entrar_desde(cliente, CELULAR)
    sin_usar = entrar_desde(cliente, FIREFOX)
    cliente.get("/sesion/abiertas", headers=celular)
    datos = cliente.post("/sesion/abiertas/cerrar-otras", headers=compu).json()
    assert datos["cerradas"] == 1 and datos["otras"] == 0
    assert cliente.get("/sesion/abiertas", headers=celular).status_code == 401
    assert cliente.get("/sesion/abiertas", headers=sin_usar).status_code == 401
    assert cliente.get("/sesion/abiertas", headers=compu).status_code == 200


def test_no_se_pueden_cerrar_sesiones_de_otro_usuario(cliente, entrar):
    ana = entrar_desde(cliente, CHROME)
    mia = cliente.get("/sesion/abiertas", headers=ana).json()["sesiones"][0]
    carla = entrar("carla@voyage.test")
    assert cliente.post(f"/sesion/abiertas/{mia['id_sesion']}/cerrar", headers=carla).status_code == 404
    assert cliente.get("/sesion/abiertas", headers=ana).status_code == 200


def test_cerrar_sesion_la_marca_como_cerrada(cliente):
    compu = entrar_desde(cliente, CHROME)
    assert cliente.post("/sesion/cerrar", headers=compu).status_code == 200
    assert cliente.get("/sesion/abiertas", headers=compu).status_code == 401


def test_los_tokens_viejos_sin_identificador_siguen_andando(cliente, bd):
    id_usuario = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test'")[0]["id_usuario"]
    ses = Sesion.create(id_usuario, "Viajero")
    ses.id_sesion = None
    cabecera = {"Authorization": "Bearer " + ses.generar_token()}
    datos = cliente.get("/sesion/abiertas", headers=cabecera).json()
    assert datos["sesiones"] == []
    assert cliente.post("/sesion/abiertas/cerrar-otras", headers=cabecera).status_code == 409


def test_si_falta_la_tabla_la_app_sigue_andando(cliente, bd):
    compu = entrar_desde(cliente, CHROME)
    bd("RENAME TABLE SESIONES_ABIERTAS TO SESIONES_ABIERTAS_APARTE")
    try:
        assert cliente.get("/notificaciones/configuracion", headers=compu).status_code == 200
    finally:
        bd("RENAME TABLE SESIONES_ABIERTAS_APARTE TO SESIONES_ABIERTAS")