from datetime import datetime, timedelta

from tests.test_unirse_viaje import crear_grupo
from tests.test_viajes_grupales import INICIO


def viaje_grupal_confirmado(cliente, entrar, bd):
    grupo = crear_grupo(cliente, entrar, bd)
    cliente.post("/viajes/unirse", headers=entrar("ana@voyage.test"), json={"codigo": grupo["codigo_invitacion"]})
    id_itinerario = bd("SELECT id_itinerario FROM GRUPO_VIAJE WHERE id_grupo = %s", (grupo["id_grupo"],))[0]["id_itinerario"]
    bd("UPDATE ITINERARIOS SET estado = 'Confirmado' WHERE id_itinerario = %s", (id_itinerario,))
    bd("INSERT INTO DIA_ITINERARIO (id_itinerario, fecha, distancia_total_recorrida, tiempo_total_traslado, dia) "
       "VALUES (%s, %s, 0, 0, 1)", (id_itinerario, INICIO))
    bd("INSERT INTO ACTIVIDADES (descripcion, id_poi) SELECT 'Colección permanente', id_poi FROM PUNTO_DE_INTERES "
       "WHERE nombre = 'Museo Castagnino'")
    id_actividad = bd("SELECT MAX(id_actividad) AS id FROM ACTIVIDADES")[0]["id"]
    bd("INSERT INTO DIA_ACT (id_itinerario, fecha, id_actividad, orden_secuencia, hora_inicio_prevista, hora_fin_prevista) "
       "VALUES (%s, %s, %s, 1, '10:00', '11:30')", (id_itinerario, INICIO, id_actividad))
    return id_itinerario


def poi(bd, nombre):
    return bd("SELECT id_poi FROM PUNTO_DE_INTERES WHERE nombre = %s", (nombre,))[0]["id_poi"]


def propuesta(bd, **cambios):
    datos = {
        "fecha": INICIO.isoformat(),
        "id_poi": poi(bd, "Bar El Cairo"),
        "hora_inicio": "12:00",
        "fecha_cierre_votacion": (datetime.combine(INICIO, datetime.min.time()) - timedelta(hours=4)).isoformat(),
        "comentario": "Almorzamos ahí",
    }
    return {**datos, **cambios}


def proponer(cliente, entrar, id_itinerario, datos, mail="ana@voyage.test"):
    return cliente.post(f"/itinerarios/{id_itinerario}/propuestas", headers=entrar(mail), json=datos)


def test_paso_1_el_dia_muestra_estado_de_las_actividades(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    dia = cliente.get(f"/itinerarios/{id_itinerario}", headers=entrar("ana@voyage.test")).json()["dias"][0]
    assert [(a["nombre"], a["orden"], a["estado"]) for a in dia["actividades"]] == [("Museo Castagnino", 1, None)]


def test_paso_2_lugares_para_proponer_sin_los_del_dia(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    lugares = cliente.get(f"/itinerarios/{id_itinerario}/propuestas/lugares", headers=entrar("ana@voyage.test"),
                          params={"fecha": INICIO.isoformat(), "texto": ""}).json()
    nombres = [l["nombre"] for l in lugares]
    assert "Bar El Cairo" in nombres
    assert "Museo Castagnino" not in nombres


def test_pasos_3_y_4_un_integrante_propone_y_se_notifica(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    respuesta = proponer(cliente, entrar, id_itinerario, propuesta(bd))
    assert respuesta.status_code == 200, respuesta.text
    datos = respuesta.json()
    assert datos["mensaje"] == "Propuesta enviada al grupo"
    assert datos["notificados"] == 1
    assert [(a["nombre"], a["estado"]) for a in datos["dia"]["actividades"]] == [
        ("Museo Castagnino", None), ("Bar El Cairo", "En votación")]
    fila = bd("SELECT da.estado, da.fecha_cierre_votacion, da.hora_inicio_prevista, a.descripcion FROM DIA_ACT da "
              "JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad WHERE da.estado = 'En votación'")[0]
    assert fila["fecha_cierre_votacion"] == datetime.combine(INICIO, datetime.min.time()) - timedelta(hours=4)
    assert fila["descripcion"] == "Almorzamos ahí"
    aviso = bd("SELECT n.titulo, n.mensaje, n.destino, u.mail FROM NOTIFICACIONES n JOIN USUARIOS u ON u.id_usuario = n.id_usuario "
               "JOIN TIPOS_NOTIFICACION t ON t.id_tipo = n.id_tipo WHERE t.nombre = 'Votaciones del grupo'")
    assert [a["mail"] for a in aviso] == ["pedro@voyage.test"]
    assert aviso[0]["titulo"] == "Nueva votación en Rosario con amigas"
    assert "Bar El Cairo" in aviso[0]["mensaje"]
    assert aviso[0]["destino"].startswith("itinerario:")


def test_4_respeta_la_configuracion_de_notificaciones(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    bd("INSERT INTO CONFIG_NOTIF (id_usuario, id_tipo, activa) SELECT u.id_usuario, t.id_tipo, FALSE "
       "FROM USUARIOS u, TIPOS_NOTIFICACION t WHERE u.mail = 'pedro@voyage.test' AND t.nombre = 'Votaciones del grupo'")
    assert proponer(cliente, entrar, id_itinerario, propuesta(bd)).json()["notificados"] == 0


def test_2a_el_lugar_ya_forma_parte_del_dia(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    respuesta = proponer(cliente, entrar, id_itinerario, propuesta(bd, id_poi=poi(bd, "Museo Castagnino"), hora_inicio="15:00"))
    assert respuesta.status_code == 409
    assert respuesta.json()["detail"]["mensaje"] == "El lugar ya forma parte del día"
    proponer(cliente, entrar, id_itinerario, propuesta(bd))
    otra = proponer(cliente, entrar, id_itinerario, propuesta(bd, hora_inicio="20:00"), "pedro@voyage.test")
    assert otra.json()["detail"]["codigo"] == "2.a"


def test_3a_conflicto_de_horario_con_alternativas(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    respuesta = proponer(cliente, entrar, id_itinerario, propuesta(bd, hora_inicio="10:30"))
    assert respuesta.status_code == 409
    detalle = respuesta.json()["detail"]
    assert detalle["mensaje"] == "Conflicto de horario con otra actividad"
    assert detalle["opciones"] == ["09:00", "11:30", "11:45"]
    assert bd("SELECT * FROM DIA_ACT WHERE estado = 'En votación'") == []
    assert proponer(cliente, entrar, id_itinerario, propuesta(bd, hora_inicio="11:30")).status_code == 200


def test_3a_local_cerrado(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    respuesta = proponer(cliente, entrar, id_itinerario, propuesta(bd, id_poi=poi(bd, "Bodega del Puerto"), hora_inicio="12:00"))
    detalle = respuesta.json()["detail"]
    assert detalle["mensaje"] == "Local cerrado en ese horario"
    assert all(o >= "17:00" for o in detalle["opciones"])


def test_3b_cierre_no_anterior_al_dia(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    for cierre in (datetime.combine(INICIO, datetime.min.time()), datetime.now() - timedelta(hours=1)):
        respuesta = proponer(cliente, entrar, id_itinerario, propuesta(bd, fecha_cierre_votacion=cierre.isoformat()))
        assert respuesta.status_code == 400
        assert respuesta.json()["detail"]["codigo"] == "3.b"
    assert bd("SELECT * FROM DIA_ACT WHERE estado = 'En votación'") == []


def test_precondiciones(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    assert proponer(cliente, entrar, id_itinerario, propuesta(bd), "victor@voyage.test").status_code == 404
    individual = bd("SELECT i.id_itinerario FROM ITINERARIOS i LEFT JOIN GRUPO_VIAJE g ON g.id_itinerario = i.id_itinerario "
                    "JOIN USUARIOS u ON u.id_usuario = i.id_usuario_creador WHERE g.id_grupo IS NULL AND u.mail = 'ana@voyage.test'")[0]["id_itinerario"]
    assert proponer(cliente, entrar, individual, propuesta(bd)).status_code == 403
    bd("UPDATE ITINERARIOS SET estado = 'Pendiente' WHERE id_itinerario = %s", (id_itinerario,))
    assert proponer(cliente, entrar, id_itinerario, propuesta(bd)).json()["detail"]["mensaje"] == "El itinerario todavía no está confirmado"


def test_datos_invalidos(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    assert proponer(cliente, entrar, id_itinerario, propuesta(bd, hora_inicio="25:00")).status_code == 422
    assert proponer(cliente, entrar, id_itinerario, propuesta(bd, comentario="a" * 201)).status_code == 422
    otra_ciudad = bd("SELECT p.id_poi FROM PUNTO_DE_INTERES p JOIN CIUDADES c ON c.id_ciudad = p.id_ciudad "
                     "WHERE c.nombre_ciudad <> 'Rosario' LIMIT 1")
    if otra_ciudad:
        assert proponer(cliente, entrar, id_itinerario, propuesta(bd, id_poi=otra_ciudad[0]["id_poi"])).json()["detail"]["codigo"] == "lugar"
    dia_ajeno = propuesta(bd, fecha=(INICIO + timedelta(days=1)).isoformat())
    assert proponer(cliente, entrar, id_itinerario, dia_ajeno).status_code == 404