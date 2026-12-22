from datetime import date, timedelta

from tests.test_compartir_itinerario import compartir, itinerario_de_ana
from tests.test_proponer_actividad import viaje_grupal_confirmado
from tests.test_registrar_voto import con_votacion, votar


def preparar(cliente, entrar, id_itinerario, mail="ana@voyage.test"):
    return cliente.get(f"/itinerarios/{id_itinerario}/cancelar", headers=entrar(mail))


def cancelar(cliente, entrar, id_itinerario, mail="ana@voyage.test"):
    return cliente.post(f"/itinerarios/{id_itinerario}/cancelar", headers=entrar(mail))


def estado(bd, id_itinerario):
    return bd("SELECT estado FROM ITINERARIOS WHERE id_itinerario = %s", (id_itinerario,))[0]["estado"]


def test_paso_1_pide_confirmacion_sin_cambiar_nada(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    respuesta = preparar(cliente, entrar, id_itinerario)
    assert respuesta.status_code == 200, respuesta.text
    datos = respuesta.json()
    assert datos["confirmacion"] == "El viaje dejará de figurar entre tus próximos viajes"
    assert datos["es_grupal"] is False and datos["aviso_grupo"] is None
    assert estado(bd, id_itinerario) == "Confirmado"


def test_paso_2_cancela_y_lo_quita_de_los_proximos(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    respuesta = cancelar(cliente, entrar, id_itinerario)
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["mensaje"] == "El viaje fue cancelado"
    assert estado(bd, id_itinerario) == "Cancelado"
    viajes = cliente.get("/viajes", headers=entrar("ana@voyage.test")).json()
    assert id_itinerario not in [v["id_itinerario"] for v in viajes["proximos"]]
    pasado = next(v for v in viajes["pasados"] if v["id_itinerario"] == id_itinerario)
    assert pasado["estado"] == "Cancelado"
    assert bd("SELECT COUNT(*) AS n FROM DIA_ACT WHERE id_itinerario = %s", (id_itinerario,))[0]["n"] > 0


def test_1a_solo_el_creador_del_grupo_puede_cancelar(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    for accion in (preparar, cancelar):
        respuesta = accion(cliente, entrar, id_itinerario)
        assert respuesta.status_code == 403
        assert respuesta.json()["detail"]["mensaje"] == "Solo el creador del grupo puede cancelar el viaje"
    assert estado(bd, id_itinerario) == "Confirmado"


def test_2a_si_no_confirma_el_itinerario_no_cambia(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    preparar(cliente, entrar, id_itinerario)
    assert estado(bd, id_itinerario) == "Confirmado"
    assert cliente.get(f"/itinerarios/{id_itinerario}", headers=entrar("ana@voyage.test")).json()["puede_cancelar"] is True


def test_2b_viaje_grupal_notifica_a_los_integrantes(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    datos = preparar(cliente, entrar, id_itinerario, mail="pedro@voyage.test").json()
    assert datos["es_grupal"] is True and datos["aviso_grupo"]
    respuesta = cancelar(cliente, entrar, id_itinerario, mail="pedro@voyage.test")
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["notificados"] == 1
    avisos = bd("SELECT n.titulo, n.mensaje, n.destino, u.mail FROM NOTIFICACIONES n JOIN USUARIOS u ON u.id_usuario = n.id_usuario "
                "WHERE n.titulo = 'Viaje cancelado'")
    assert len(avisos) == 1 and avisos[0]["mail"] == "ana@voyage.test"
    grupo = bd("SELECT nombre_grupo FROM GRUPO_VIAJE WHERE id_itinerario = %s", (id_itinerario,))[0]["nombre_grupo"]
    assert avisos[0]["mensaje"] == f"Pedro Premium canceló el viaje {grupo}"
    assert avisos[0]["destino"] == f"itinerario:{id_itinerario}"


def test_precondiciones(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    assert cancelar(cliente, entrar, id_itinerario, mail="sofia@voyage.test").status_code == 404
    assert cliente.post(f"/itinerarios/{id_itinerario}/cancelar").status_code == 401
    assert cancelar(cliente, entrar, 999999).status_code == 404
    assert cancelar(cliente, entrar, id_itinerario).status_code == 200
    otra_vez = cancelar(cliente, entrar, id_itinerario)
    assert otra_vez.status_code == 409 and otra_vez.json()["detail"]["mensaje"] == "El viaje ya está cancelado"
    assert cliente.get(f"/itinerarios/{id_itinerario}", headers=entrar("ana@voyage.test")).json()["puede_cancelar"] is False


def test_un_viaje_terminado_no_se_cancela(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    bd("UPDATE ITINERARIOS SET fecha_inicio = %s, fecha_fin = %s WHERE id_itinerario = %s",
       (date.today() - timedelta(days=10), date.today() - timedelta(days=5), id_itinerario))
    respuesta = cancelar(cliente, entrar, id_itinerario)
    assert respuesta.status_code == 409
    assert estado(bd, id_itinerario) == "Confirmado"


def test_un_viaje_cancelado_no_se_comparte_ni_se_vota(cliente, entrar, bd):
    id_itinerario, id_actividad = con_votacion(cliente, entrar, bd)
    assert cancelar(cliente, entrar, id_itinerario, mail="pedro@voyage.test").status_code == 200
    assert compartir(cliente, entrar, id_itinerario).status_code == 409
    assert votar(cliente, entrar, id_itinerario, id_actividad, "A favor").status_code == 403