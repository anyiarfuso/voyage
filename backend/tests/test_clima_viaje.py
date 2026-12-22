from datetime import date, timedelta

from app.servicios_externos.api_clima import ApiClima
from tests.test_avisos_automaticos import avisos, viaje_de_ana
from tests.test_proponer_actividad import viaje_grupal_confirmado
from app.tareas_diarias import ejecutar_tareas


def pedir_clima(cliente, entrar, id_itinerario, mail="ana@voyage.test"):
    return cliente.get(f"/itinerarios/{id_itinerario}/clima", headers=entrar(mail))


def test_pronostico_dia_por_dia_con_consejos(cliente, entrar, bd, clima):
    id_itinerario = viaje_de_ana(bd, 1)
    respuesta = pedir_clima(cliente, entrar, id_itinerario)
    assert respuesta.status_code == 200, respuesta.text
    datos = respuesta.json()
    assert datos["ciudad"] == "Rosario"
    assert [d["dia"] for d in datos["dias"]] == [1, 2, 3, 4, 5]
    assert datos["dias"][0] == {
        "fecha": (date.today() + timedelta(days=1)).isoformat(), "dia": 1, "estado": "lluvia",
        "descripcion": "Lluvia", "maxima": 30, "minima": 18, "lluvia": 80, "horas": [],
    }
    assert datos["consejos"][0].startswith("Llevá paraguas el ")
    assert datos["aviso"] is None


def test_viaje_lejano_avisa_desde_cuando_hay_pronostico(cliente, entrar, bd, clima):
    id_itinerario = viaje_de_ana(bd, 30)
    datos = pedir_clima(cliente, entrar, id_itinerario).json()
    assert datos["dias"] == []
    assert datos["aviso"].startswith("El pronóstico va a estar disponible desde el ")
    assert clima == []


def test_viaje_terminado(cliente, entrar, bd):
    id_itinerario = viaje_de_ana(bd, -10)
    assert pedir_clima(cliente, entrar, id_itinerario).json()["aviso"] == "El viaje ya terminó, no hay pronóstico para mostrar."


def test_viaje_en_curso_muestra_desde_hoy(cliente, entrar, bd):
    id_itinerario = viaje_de_ana(bd, -2)
    datos = pedir_clima(cliente, entrar, id_itinerario).json()
    assert [d["dia"] for d in datos["dias"]] == [3, 4, 5]


def test_si_falla_open_meteo_avisa(cliente, entrar, bd, monkeypatch):
    def falla(*args):
        raise ConnectionError("sin internet")
    monkeypatch.setattr(ApiClima, "pronostico", falla)
    respuesta = pedir_clima(cliente, entrar, viaje_de_ana(bd, 1))
    assert respuesta.status_code == 503
    assert respuesta.json()["detail"]["codigo"] == "clima"


def test_solo_lo_ven_los_del_viaje(cliente, entrar, bd):
    id_itinerario = viaje_de_ana(bd, 1)
    assert pedir_clima(cliente, entrar, id_itinerario, mail="pedro@voyage.test").status_code == 404
    assert cliente.get(f"/itinerarios/{id_itinerario}/clima").status_code == 401
    grupal = viaje_grupal_confirmado(cliente, entrar, bd)
    assert pedir_clima(cliente, entrar, grupal, mail="pedro@voyage.test").status_code == 200


def test_la_notificacion_del_clima_abre_la_pantalla_del_clima(bd):
    id_itinerario = viaje_de_ana(bd, 2)
    ejecutar_tareas()
    assert avisos(bd, "ana@voyage.test", "Clima en el destino")[0]["destino"] == f"clima:{id_itinerario}"



def test_pronostico_hora_por_hora(cliente, entrar, bd, monkeypatch):
    def pronostico(self, latitud, longitud, zona_horaria, desde, hasta):
        return [{"fecha": desde.isoformat(), "codigo": 0, "maxima": 31.2, "minima": 17.8, "lluvia": 10,
                 "horas": [{"hora": h, "temperatura": 17.6 + h * 0.5, "lluvia": 5 if h < 18 else 40,
                            "codigo": 0 if h < 18 else 61} for h in range(24)]}]
    monkeypatch.setattr(ApiClima, "pronostico", pronostico)
    dia = pedir_clima(cliente, entrar, viaje_de_ana(bd, 1)).json()["dias"][0]
    assert len(dia["horas"]) == 24
    assert dia["horas"][0] == {"hora": 0, "temperatura": 18, "lluvia": 5, "estado": "soleado"}
    assert dia["horas"][20] == {"hora": 20, "temperatura": 28, "lluvia": 40, "estado": "lluvia"}