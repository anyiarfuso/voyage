import re

from app.dispositivos import describir, ocultar_ip

CHROME_WINDOWS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
FIREFOX_LINUX = "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0"
SAFARI_IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 Version/18.1 Mobile/15E148 Safari/604.1"
CONTRASENIA = "Prueba123"


def entrar_desde(cliente, agente, mail="ana@voyage.test"):
    return cliente.post("/sesion", json={"mail": mail, "contrasenia": CONTRASENIA}, headers={"User-Agent": agente})


def alertas(correos):
    return [c for c in correos if c["asunto"].startswith("¿Fuiste vos?")]


def token_alerta(correo):
    return re.search(r"no_fui_yo=([\w-]+)", correo["cuerpo"]).group(1)


def test_describe_el_dispositivo():
    assert describir(CHROME_WINDOWS) == "Chrome en Windows"
    assert describir(FIREFOX_LINUX) == "Firefox en Linux"
    assert describir(SAFARI_IPHONE) == "Safari en iPhone"
    assert describir("") == "Navegador desconocido en sistema desconocido"
    assert ocultar_ip("190.12.34.56") == "190.12.34.x"


def test_el_primer_dispositivo_y_los_conocidos_no_avisan(cliente, correos, bd):
    assert entrar_desde(cliente, CHROME_WINDOWS).json()["dispositivo_nuevo"] is False
    assert entrar_desde(cliente, CHROME_WINDOWS).json()["dispositivo_nuevo"] is False
    assert alertas(correos) == []
    filas = bd("SELECT d.descripcion, d.estado, d.token_alerta FROM DISPOSITIVOS_CONOCIDOS d "
               "JOIN USUARIOS u ON u.id_usuario = d.id_usuario WHERE u.mail = 'ana@voyage.test'")
    assert filas == [{"descripcion": "Chrome en Windows", "estado": "Confiable", "token_alerta": None}]


def test_un_dispositivo_nuevo_manda_el_mail(cliente, correos, bd):
    entrar_desde(cliente, CHROME_WINDOWS)
    respuesta = entrar_desde(cliente, FIREFOX_LINUX)
    assert respuesta.status_code == 200 and respuesta.json()["dispositivo_nuevo"] is True
    enviados = alertas(correos)
    assert len(enviados) == 1 and enviados[0]["mail"] == "ana@voyage.test"
    assert "Firefox en Linux" in enviados[0]["cuerpo"] and "no_fui_yo=" in enviados[0]["cuerpo"]
    guardado = bd("SELECT token_alerta FROM DISPOSITIVOS_CONOCIDOS WHERE descripcion = 'Firefox en Linux'")[0]
    assert guardado["token_alerta"] != token_alerta(enviados[0])
    entrar_desde(cliente, FIREFOX_LINUX)
    assert len(alertas(correos)) == 1


def test_no_fui_yo_cierra_todas_las_sesiones(cliente, correos, bd):
    sesion_vieja = {"Authorization": "Bearer " + entrar_desde(cliente, CHROME_WINDOWS).json()["token_sesion"]}
    entrar_desde(cliente, FIREFOX_LINUX)
    token = token_alerta(alertas(correos)[0])
    assert cliente.get("/notificaciones", headers=sesion_vieja).status_code == 200
    respuesta = cliente.post("/sesion/no-fui-yo", json={"token": token})
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["mensaje"] == "Cerramos todas las sesiones de tu cuenta"
    assert cliente.get("/notificaciones", headers=sesion_vieja).status_code == 401
    estado = bd("SELECT estado, token_alerta FROM DISPOSITIVOS_CONOCIDOS WHERE descripcion = 'Firefox en Linux'")[0]
    assert estado == {"estado": "Bloqueado", "token_alerta": None}
    assert cliente.post("/sesion/no-fui-yo", json={"token": token}).status_code == 400
    assert entrar_desde(cliente, FIREFOX_LINUX).json()["dispositivo_nuevo"] is True


def test_enlace_invalido_o_vencido(cliente, correos, bd):
    assert cliente.post("/sesion/no-fui-yo", json={"token": "x" * 40}).status_code == 400
    assert cliente.post("/sesion/no-fui-yo", json={"token": "corto"}).status_code == 422
    entrar_desde(cliente, CHROME_WINDOWS)
    entrar_desde(cliente, FIREFOX_LINUX)
    bd("UPDATE DISPOSITIVOS_CONOCIDOS SET vencimiento_alerta = DATE_SUB(NOW(), INTERVAL 1 DAY)")
    assert cliente.post("/sesion/no-fui-yo", json={"token": token_alerta(alertas(correos)[0])}).status_code == 400


def test_un_login_fallido_no_registra_dispositivo(cliente, correos, bd):
    cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Otra1234"}, headers={"User-Agent": FIREFOX_LINUX})
    assert bd("SELECT COUNT(*) AS n FROM DISPOSITIVOS_CONOCIDOS")[0]["n"] == 0