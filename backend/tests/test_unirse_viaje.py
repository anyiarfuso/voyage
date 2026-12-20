from datetime import date, timedelta

import pytest

from app.controladores import controlador_unirse_viaje
from tests.test_viajes_grupales import viaje


@pytest.fixture(autouse=True)
def limpiar_intentos():
    controlador_unirse_viaje.intentos_codigo.clear()
    yield
    controlador_unirse_viaje.intentos_codigo.clear()


def crear_grupo(cliente, entrar, bd):
    return cliente.post("/viajes-grupales", headers=entrar("pedro@voyage.test"), json=viaje(bd)).json()


def test_mis_viajes_muestra_individuales_y_grupales(cliente, entrar, bd):
    crear_grupo(cliente, entrar, bd)
    viajes_pedro = cliente.get("/viajes", headers=entrar("pedro@voyage.test")).json()
    assert [v["titulo"] for v in viajes_pedro["proximos"]] == ["Rosario con amigas"]
    assert viajes_pedro["proximos"][0]["tipo"] == "Grupal"
    assert viajes_pedro["proximos"][0]["tiene_itinerario"] is False
    viajes_ana = cliente.get("/viajes", headers=entrar("ana@voyage.test")).json()
    assert viajes_ana["proximos"][0]["titulo"] == "Rosario"
    assert viajes_ana["proximos"][0]["tipo"] == "Individual"
    assert viajes_ana["proximos"][0]["cant_actividades"] == 4
    assert viajes_ana["proximos"][0]["estado"] == "Confirmado"


def test_unirse_con_codigo(cliente, entrar, bd):
    grupo = crear_grupo(cliente, entrar, bd)
    respuesta = cliente.post("/viajes/unirse", headers=entrar("ana@voyage.test"),
                             json={"codigo": " " + grupo["codigo_invitacion"].lower() + " "})
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["ya_integrante"] is False
    assert datos["mensaje"] == "Te sumaste a Rosario con amigas"
    assert datos["grupo"]["integrantes"][0]["es_creador"] is True
    assert len(datos["grupo"]["integrantes"]) == 2
    fila = bd("SELECT gu.id_usuario_creador, u.mail FROM GRUPOS_USUARIO gu JOIN USUARIOS u ON u.id_usuario = gu.id_usuario "
              "WHERE u.mail = 'ana@voyage.test'")[0]
    creador = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'pedro@voyage.test'")[0]["id_usuario"]
    assert fila["id_usuario_creador"] == creador
    titulos = [v["titulo"] for v in cliente.get("/viajes", headers=entrar("ana@voyage.test")).json()["proximos"]]
    assert "Rosario con amigas" in titulos


def test_paso_4_notifica_al_creador(cliente, entrar, bd):
    grupo = crear_grupo(cliente, entrar, bd)
    cliente.post("/viajes/unirse", headers=entrar("ana@voyage.test"), json={"codigo": grupo["codigo_invitacion"]})
    creador = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'pedro@voyage.test'")[0]["id_usuario"]
    aviso = bd("SELECT titulo, mensaje, destino FROM NOTIFICACIONES WHERE id_usuario = %s", (creador,))
    assert aviso[0]["titulo"] == "Nuevo integrante en Rosario con amigas"
    assert aviso[0]["mensaje"].endswith("se sumó al viaje. Ahora son 2 integrantes.")
    assert aviso[0]["destino"] == f"grupo:{grupo['id_grupo']}"

def test_2a_codigo_inexistente(cliente, entrar, bd):
    respuesta = cliente.post("/viajes/unirse", headers=entrar("ana@voyage.test"), json={"codigo": "VYG-NOEXISTE"})
    assert respuesta.status_code == 404
    assert respuesta.json()["detail"]["mensaje"] == "Código inexistente"


def test_2b_viaje_finalizado_o_cancelado(cliente, entrar, bd):
    grupo = crear_grupo(cliente, entrar, bd)
    bd("UPDATE ITINERARIOS SET estado = 'Cancelado' WHERE id_itinerario = %s", (grupo["id_itinerario"],))
    respuesta = cliente.post("/viajes/unirse", headers=entrar("ana@voyage.test"), json={"codigo": grupo["codigo_invitacion"]})
    assert respuesta.status_code == 410
    assert respuesta.json()["detail"]["mensaje"] == "El viaje ya no está disponible"
    bd("UPDATE ITINERARIOS SET estado = 'Pendiente', fecha_inicio = %s, fecha_fin = %s WHERE id_itinerario = %s",
       (date.today() - timedelta(days=5), date.today() - timedelta(days=1), grupo["id_itinerario"]))
    vencido = cliente.post("/viajes/unirse", headers=entrar("ana@voyage.test"), json={"codigo": grupo["codigo_invitacion"]})
    assert vencido.json()["detail"]["codigo"] == "2.b"
    assert len(bd("SELECT * FROM GRUPOS_USUARIO")) == 1


def test_2c_ya_integra_el_grupo(cliente, entrar, bd):
    grupo = crear_grupo(cliente, entrar, bd)
    cabecera = entrar("ana@voyage.test")
    cliente.post("/viajes/unirse", headers=cabecera, json={"codigo": grupo["codigo_invitacion"]})
    otra_vez = cliente.post("/viajes/unirse", headers=cabecera, json={"codigo": grupo["codigo_invitacion"]}).json()
    assert otra_vez["ya_integrante"] is True
    assert otra_vez["mensaje"] == "Ya integrás este viaje"
    creador = cliente.post("/viajes/unirse", headers=entrar("pedro@voyage.test"), json={"codigo": grupo["codigo_invitacion"]}).json()
    assert creador["ya_integrante"] is True
    assert len(bd("SELECT * FROM GRUPOS_USUARIO")) == 2


def test_plan_basico_puede_unirse(cliente, entrar, bd):
    grupo = crear_grupo(cliente, entrar, bd)
    assert cliente.get("/viajes-grupales/disponible", headers=entrar("sofia@voyage.test")).json()["premium"] is False
    respuesta = cliente.post("/viajes/unirse", headers=entrar("sofia@voyage.test"), json={"codigo": grupo["codigo_invitacion"]})
    assert respuesta.status_code == 200


def test_limite_de_intentos(cliente, entrar, bd):
    grupo = crear_grupo(cliente, entrar, bd)
    cabecera = entrar("ana@voyage.test")
    for i in range(10):
        assert cliente.post("/viajes/unirse", headers=cabecera, json={"codigo": f"VYG-MAL{i}"}).status_code == 404
    bloqueado = cliente.post("/viajes/unirse", headers=cabecera, json={"codigo": grupo["codigo_invitacion"]})
    assert bloqueado.status_code == 429
    assert bloqueado.json()["detail"]["mensaje"].startswith("Demasiados intentos")
    assert cliente.post("/viajes/unirse", headers=entrar("sofia@voyage.test"), json={"codigo": grupo["codigo_invitacion"]}).status_code == 200


def test_solo_viajeros_y_codigo_largo(cliente, entrar, bd):
    assert cliente.get("/viajes", headers=entrar("carla@voyage.test")).status_code == 403
    assert cliente.post("/viajes/unirse", headers=entrar("ana@voyage.test"), json={"codigo": "X" * 21}).status_code == 422