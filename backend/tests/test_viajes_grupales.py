import re
from datetime import date, timedelta

INICIO = date.today() + timedelta(days=30)
FIN = INICIO + timedelta(days=3)


def id_rosario(bd):
    return bd("SELECT id_ciudad FROM CIUDADES WHERE nombre_ciudad = 'Rosario'")[0]["id_ciudad"]


def viaje(bd, **cambios):
    datos = {
        "nombre_grupo": "Rosario con amigas",
        "descripcion": "Fin de semana largo",
        "id_ciudad": id_rosario(bd),
        "fecha_inicio": INICIO.isoformat(),
        "fecha_fin": FIN.isoformat(),
        "presupuesto_medio": 250000,
    }
    return {**datos, **cambios}


def test_solo_premium_puede_crear(cliente, entrar, bd):
    respuesta = cliente.post("/viajes-grupales", headers=entrar("ana@voyage.test"), json=viaje(bd))
    assert respuesta.status_code == 403
    assert respuesta.json()["detail"]["codigo"] == "premium"
    assert bd("SELECT * FROM GRUPO_VIAJE") == []
    assert cliente.get("/viajes-grupales/disponible", headers=entrar("ana@voyage.test")).json() == {"premium": False}
    assert cliente.get("/viajes-grupales/disponible", headers=entrar("pedro@voyage.test")).json() == {"premium": True}


def test_crear_viaje_grupal(cliente, entrar, bd):
    respuesta = cliente.post("/viajes-grupales", headers=entrar("pedro@voyage.test"), json=viaje(bd))
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert re.fullmatch(r"VYG-[A-HJ-NP-Z2-9]{8}", datos["codigo_invitacion"])
    assert datos["vigente_hasta"] == FIN.isoformat()
    assert datos["codigo_invitacion"] in datos["mensaje_invitacion"]
    assert "Rosario con amigas" in datos["mensaje_invitacion"]
    pedro = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'pedro@voyage.test'")[0]["id_usuario"]
    grupo = bd("SELECT * FROM GRUPO_VIAJE")[0]
    itinerario = bd("SELECT * FROM ITINERARIOS WHERE id_itinerario = %s", (grupo["id_itinerario"],))[0]
    assert grupo["nombre_grupo"] == "Rosario con amigas"
    assert float(grupo["presupuesto_medio"]) == 250000
    assert itinerario["id_usuario_creador"] == pedro
    assert itinerario["id_ciudad"] == id_rosario(bd)
    assert itinerario["fecha_inicio"] == INICIO
    assert bd("SELECT id_usuario, id_usuario_creador FROM GRUPOS_USUARIO") == [{"id_usuario": pedro, "id_usuario_creador": pedro}]


def test_la_prueba_gratuita_tambien_sirve(cliente, entrar, bd):
    bd("INSERT INTO SUSCRIPCIONES (fecha_vencimiento, fecha_inicio, estado_suscripcion, id_usuario, id_plan) "
       "SELECT CURDATE() + INTERVAL 7 DAY, CURDATE(), 'Activa', u.id_usuario, p.id_plan FROM USUARIOS u, PLANES p "
       "WHERE u.mail = 'sofia@voyage.test' AND p.nombre = 'Prueba gratuita'")
    assert cliente.post("/viajes-grupales", headers=entrar("sofia@voyage.test"), json=viaje(bd)).status_code == 200


def test_suscripcion_vencida_no_sirve(cliente, entrar, bd):
    bd("UPDATE SUSCRIPCIONES SET fecha_vencimiento = CURDATE() - INTERVAL 1 DAY")
    assert cliente.post("/viajes-grupales", headers=entrar("pedro@voyage.test"), json=viaje(bd)).status_code == 403


def test_2a_datos_obligatorios(cliente, entrar, bd):
    respuesta = cliente.post("/viajes-grupales", headers=entrar("pedro@voyage.test"),
                             json=viaje(bd, nombre_grupo="   ", id_ciudad=None, presupuesto_medio=None))
    assert respuesta.json()["detail"]["mensaje"] == "Datos obligatorios incompletos"
    assert respuesta.json()["detail"]["opciones"] == ["Nombre del viaje", "Destino", "Presupuesto por persona"]
    inexistente = cliente.post("/viajes-grupales", headers=entrar("pedro@voyage.test"), json=viaje(bd, id_ciudad=99999))
    assert inexistente.json()["detail"]["opciones"] == ["Destino"]


def test_2b_fechas_invalidas(cliente, entrar, bd):
    cabecera = entrar("pedro@voyage.test")
    pasada = cliente.post("/viajes-grupales", headers=cabecera, json=viaje(bd, fecha_inicio=(date.today() - timedelta(days=1)).isoformat()))
    al_reves = cliente.post("/viajes-grupales", headers=cabecera, json=viaje(bd, fecha_fin=(INICIO - timedelta(days=1)).isoformat()))
    assert pasada.json()["detail"] == {"codigo": "2.b", "mensaje": "Fechas inválidas", "opciones": None}
    assert al_reves.json()["detail"]["codigo"] == "2.b"
    assert bd("SELECT * FROM ITINERARIOS WHERE id_usuario_creador IN (SELECT id_usuario FROM USUARIOS WHERE mail = 'pedro@voyage.test')") == []


def test_cada_grupo_tiene_un_codigo_distinto(cliente, entrar, bd):
    cabecera = entrar("pedro@voyage.test")
    codigos = {cliente.post("/viajes-grupales", headers=cabecera, json=viaje(bd)).json()["codigo_invitacion"] for _ in range(5)}
    assert len(codigos) == 5


def test_solo_los_integrantes_ven_el_grupo(cliente, entrar, bd):
    creado = cliente.post("/viajes-grupales", headers=entrar("pedro@voyage.test"), json=viaje(bd)).json()
    propio = cliente.get(f"/viajes-grupales/{creado['id_grupo']}", headers=entrar("pedro@voyage.test")).json()
    assert propio["integrantes"] == [{"nombre_completo": "Pedro Premium", "es_creador": True}]
    ajeno = cliente.get(f"/viajes-grupales/{creado['id_grupo']}", headers=entrar("ana@voyage.test"))
    assert ajeno.status_code == 404
    assert "codigo_invitacion" not in ajeno.json()["detail"]
    assert cliente.get(f"/viajes-grupales/{creado['id_grupo']}", headers=entrar("carla@voyage.test")).status_code == 403


def test_el_creador_no_puede_eliminar_su_cuenta_con_un_viaje_con_integrantes(cliente, entrar, bd):
    creado = cliente.post("/viajes-grupales", headers=entrar("pedro@voyage.test"), json=viaje(bd)).json()
    bd("INSERT INTO GRUPOS_USUARIO (id_grupo, id_usuario, id_usuario_creador) "
       "SELECT %s, a.id_usuario, p.id_usuario FROM USUARIOS a, USUARIOS p WHERE a.mail = 'ana@voyage.test' AND p.mail = 'pedro@voyage.test'",
       (creado["id_grupo"],))
    impedimentos = cliente.get("/cuenta/eliminacion", headers=entrar("pedro@voyage.test")).json()["impedimentos"]
    assert [i["codigo"] for i in impedimentos] == ["1.b"]