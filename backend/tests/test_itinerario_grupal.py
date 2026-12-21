from datetime import date, time, timedelta
from types import SimpleNamespace

import pytest

from app.controladores.controlador_itinerario import ControladorItinerario
from app.dominio.itinerario import Itinerario
from tests.test_unirse_viaje import crear_grupo


@pytest.fixture
def ia_simulada(monkeypatch, bd):
    poi = bd("SELECT id_poi FROM PUNTO_DE_INTERES WHERE nombre = 'Museo Castagnino'")[0]["id_poi"]

    def generar(self, id_usuario, id_ciudad, f_ini, f_fin, presupuesto):
        itinerario = Itinerario.create(f_ini, f_fin, presupuesto, "Pendiente", id_ciudad, id_usuario)
        dia = itinerario.agregar_dia(f_ini, 1, 0, 0)
        dia.agregar_actividad("Colección permanente", SimpleNamespace(id_poi=poi, nombre="Museo Castagnino", descripcion=""),
                              1, time(10, 0), time(11, 30))
        id_propuesta = f"p{len(self.propuestas_pendientes) + 1}-{id_usuario}"
        self.propuestas_pendientes[id_propuesta] = itinerario
        return {"id_propuesta": id_propuesta, "estado": "Pendiente", "mensaje_error": None, "dias": []}

    monkeypatch.setattr(ControladorItinerario, "generar_propuesta", generar)


def generar(cliente, entrar, id_grupo, mail="pedro@voyage.test", presupuesto="Medio"):
    return cliente.post(f"/itinerarios/propuesta-grupal/{id_grupo}", headers=entrar(mail),
                        json={"presupuesto_maximo": presupuesto})


def test_el_creador_genera_y_confirma_el_itinerario_del_grupo(cliente, entrar, bd, ia_simulada):
    grupo = crear_grupo(cliente, entrar, bd)
    cliente.post("/viajes/unirse", headers=entrar("ana@voyage.test"), json={"codigo": grupo["codigo_invitacion"]})
    id_itinerario = bd("SELECT id_itinerario FROM GRUPO_VIAJE WHERE id_grupo = %s", (grupo["id_grupo"],))[0]["id_itinerario"]
    propuesta = generar(cliente, entrar, grupo["id_grupo"])
    assert propuesta.status_code == 200, propuesta.text
    confirmado = cliente.post(f"/itinerarios/propuesta/{propuesta.json()['id_propuesta']}/confirmar", headers=entrar("pedro@voyage.test"))
    assert confirmado.json()["id_itinerario"] == id_itinerario
    assert bd("SELECT estado, presupuesto_maximo FROM ITINERARIOS WHERE id_itinerario = %s", (id_itinerario,)) == [
        {"estado": "Confirmado", "presupuesto_maximo": "Medio"}]
    visto = cliente.get(f"/itinerarios/{id_itinerario}", headers=entrar("ana@voyage.test")).json()
    assert visto["es_grupal"] is True
    assert [a["nombre"] for a in visto["dias"][0]["actividades"]] == ["Museo Castagnino"]
    viajes = cliente.get("/viajes", headers=entrar("ana@voyage.test")).json()["proximos"]
    assert any(v.get("id_grupo") == grupo["id_grupo"] and v["tiene_itinerario"] for v in viajes)


def test_solo_el_creador_puede_generar(cliente, entrar, bd, ia_simulada):
    grupo = crear_grupo(cliente, entrar, bd)
    cliente.post("/viajes/unirse", headers=entrar("ana@voyage.test"), json={"codigo": grupo["codigo_invitacion"]})
    respuesta = generar(cliente, entrar, grupo["id_grupo"], mail="ana@voyage.test")
    assert respuesta.status_code == 403
    assert cliente.get(f"/viajes-grupales/{grupo['id_grupo']}", headers=entrar("ana@voyage.test")).json()["soy_creador"] == 0
    assert cliente.get(f"/viajes-grupales/{grupo['id_grupo']}", headers=entrar("pedro@voyage.test")).json()["soy_creador"] == 1
    assert generar(cliente, entrar, 9999).status_code == 404
    assert generar(cliente, entrar, grupo["id_grupo"], presupuesto="Carísimo").status_code == 422


def test_no_se_genera_dos_veces(cliente, entrar, bd, ia_simulada):
    grupo = crear_grupo(cliente, entrar, bd)
    primera = generar(cliente, entrar, grupo["id_grupo"]).json()["id_propuesta"]
    segunda = generar(cliente, entrar, grupo["id_grupo"]).json()["id_propuesta"]
    cabecera = entrar("pedro@voyage.test")
    assert cliente.post(f"/itinerarios/propuesta/{primera}/confirmar", headers=cabecera).status_code == 200
    repetida = cliente.post(f"/itinerarios/propuesta/{segunda}/confirmar", headers=cabecera)
    assert repetida.status_code == 404
    assert repetida.json()["detail"]["codigo"] == "generado"
    assert generar(cliente, entrar, grupo["id_grupo"]).status_code == 409
    id_itinerario = bd("SELECT id_itinerario FROM GRUPO_VIAJE WHERE id_grupo = %s", (grupo["id_grupo"],))[0]["id_itinerario"]
    assert len(bd("SELECT * FROM DIA_ITINERARIO WHERE id_itinerario = %s", (id_itinerario,))) == 1


def test_el_individual_sigue_creando_itinerario_nuevo(cliente, entrar, bd, ia_simulada):
    antes = bd("SELECT COUNT(*) AS n FROM ITINERARIOS")[0]["n"]
    id_ciudad = bd("SELECT id_ciudad FROM CIUDADES LIMIT 1")[0]["id_ciudad"]
    controlador = ControladorItinerario()
    usuario = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test'")[0]["id_usuario"]
    inicio = date.today() + timedelta(days=10)
    propuesta = controlador.generar_propuesta(usuario, id_ciudad, inicio, inicio, "Bajo")
    controlador.confirmar_itinerario(propuesta["id_propuesta"], usuario)
    assert bd("SELECT COUNT(*) AS n FROM ITINERARIOS")[0]["n"] == antes + 1