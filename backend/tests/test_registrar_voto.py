from datetime import datetime, timedelta

from app.tareas_diarias import ejecutar_tareas
from tests.test_proponer_actividad import proponer, propuesta, viaje_grupal_confirmado


def con_votacion(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    datos = proponer(cliente, entrar, id_itinerario, propuesta(bd)).json()
    id_actividad = next(a["id_actividad"] for a in datos["dia"]["actividades"] if a["estado"] == "En votación")
    return id_itinerario, id_actividad


def votar(cliente, entrar, id_itinerario, id_actividad, valor, mail="ana@voyage.test", comentario=None):
    return cliente.post(f"/itinerarios/{id_itinerario}/votaciones/{id_actividad}", headers=entrar(mail),
                        json={"valor_voto": valor, "comentario": comentario})


def vencer(bd, id_actividad):
    bd("UPDATE DIA_ACT SET fecha_cierre_votacion = %s WHERE id_actividad = %s",
       (datetime.now() - timedelta(minutes=1), id_actividad))


def test_paso_1_lista_las_votaciones_abiertas(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    lista = cliente.get(f"/itinerarios/{id_itinerario}/votaciones", headers=entrar("pedro@voyage.test")).json()
    assert [(v["id_actividad"], v["nombre"], v["dia"], v["hora_inicio_prevista"]) for v in lista] == [(id_actividad, "Bar El Cairo", 1, "12:00")]
    assert lista[0]["recuento"] == {"a_favor": 0, "en_contra": 0, "porcentaje_aprobacion": 0}
    assert lista[0]["fecha_cierre_votacion"]


def test_paso_2_panel_con_los_votos_del_grupo(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    votar(cliente, entrar, id_itinerario, id_actividad, "A favor", comentario="Re va")
    panel = cliente.get(f"/itinerarios/{id_itinerario}/votaciones/{id_actividad}", headers=entrar("pedro@voyage.test")).json()
    assert panel["abierta"] is True
    assert panel["descripcion"] == "Almorzamos ahí"
    assert panel["mi_voto"] is None
    assert [(v["valor_voto"], v["comentario"], v["es_mio"]) for v in panel["votos"]] == [("A favor", "Re va", False)]


def test_paso_3_registra_el_voto_y_devuelve_el_recuento(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    votar(cliente, entrar, id_itinerario, id_actividad, "A favor")
    respuesta = votar(cliente, entrar, id_itinerario, id_actividad, "En contra", mail="pedro@voyage.test")
    assert respuesta.status_code == 200
    assert respuesta.json()["mensaje"] == "Voto registrado"
    assert respuesta.json()["recuento"] == {"a_favor": 1, "en_contra": 1, "porcentaje_aprobacion": 50}


def test_3a_si_ya_voto_se_reemplaza_el_voto(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    votar(cliente, entrar, id_itinerario, id_actividad, "A favor")
    respuesta = votar(cliente, entrar, id_itinerario, id_actividad, "En contra", comentario="Mejor no")
    assert respuesta.json()["mensaje"] == "Voto actualizado"
    assert respuesta.json()["recuento"]["en_contra"] == 1
    votos = bd("SELECT valor_voto, comentario FROM VOTO_ACTIVIDAD WHERE id_actividad = %s", (id_actividad,))
    assert votos == [{"valor_voto": "En contra", "comentario": "Mejor no"}]


def test_3b_votacion_cerrada_no_registra(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    vencer(bd, id_actividad)
    respuesta = votar(cliente, entrar, id_itinerario, id_actividad, "A favor")
    assert respuesta.status_code == 409
    assert respuesta.json()["detail"]["codigo"] == "3.b"
    assert bd("SELECT * FROM VOTO_ACTIVIDAD") == []


def test_solo_votan_los_integrantes_y_con_valores_validos(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    assert votar(cliente, entrar, id_itinerario, id_actividad, "A favor", mail="sofia@voyage.test").status_code == 404
    assert votar(cliente, entrar, id_itinerario, id_actividad, "Tal vez").status_code == 422
    assert votar(cliente, entrar, id_itinerario, id_actividad, "A favor", comentario="x" * 201).status_code == 422
    assert cliente.post(f"/itinerarios/{id_itinerario}/votaciones/{id_actividad}", json={"valor_voto": "A favor"}).status_code == 401


def test_rn10_al_cierre_queda_aprobada_con_mayoria(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    votar(cliente, entrar, id_itinerario, id_actividad, "A favor")
    vencer(bd, id_actividad)
    assert ejecutar_tareas()["votaciones_cerradas"] == 1
    assert bd("SELECT estado FROM DIA_ACT WHERE id_actividad = %s", (id_actividad,))[0]["estado"] == "Aprobada"
    aviso = bd("SELECT n.mensaje FROM NOTIFICACIONES n JOIN USUARIOS u ON u.id_usuario = n.id_usuario "
               "WHERE u.mail = 'pedro@voyage.test' AND n.titulo LIKE 'Votación cerrada%%'")
    assert aviso[0]["mensaje"].startswith("Bar El Cairo quedó aprobada")
    assert ejecutar_tareas()["votaciones_cerradas"] == 0


def test_rn10_empate_decide_el_creador(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    votar(cliente, entrar, id_itinerario, id_actividad, "En contra")
    votar(cliente, entrar, id_itinerario, id_actividad, "A favor", mail="pedro@voyage.test")
    vencer(bd, id_actividad)
    ejecutar_tareas()
    assert bd("SELECT estado FROM DIA_ACT WHERE id_actividad = %s", (id_actividad,))[0]["estado"] == "Aprobada"


def test_rn46_la_rechazada_se_quita_del_itinerario_sin_borrarla(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    votar(cliente, entrar, id_itinerario, id_actividad, "En contra")
    vencer(bd, id_actividad)
    ejecutar_tareas()
    assert bd("SELECT estado FROM DIA_ACT WHERE id_actividad = %s", (id_actividad,))[0]["estado"] == "Rechazada"
    dia = cliente.get(f"/itinerarios/{id_itinerario}", headers=entrar("ana@voyage.test")).json()["dias"][0]
    assert [(a["nombre"], a["orden"]) for a in dia["actividades"]] == [("Museo Castagnino", 1)]
    assert dia["tiempo_total_traslado"] == 0
    assert len(bd("SELECT * FROM VOTO_ACTIVIDAD WHERE id_actividad = %s", (id_actividad,))) == 1