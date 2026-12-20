from datetime import date, timedelta


def demo(bd):
    id_itinerario = bd("SELECT id_itinerario FROM ITINERARIOS")[0]["id_itinerario"]
    filas = bd(
        "SELECT p.nombre, a.id_actividad FROM DIA_ACT da JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
        "JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi WHERE da.id_itinerario = %s", (id_itinerario,))
    return id_itinerario, {f["nombre"]: f["id_actividad"] for f in filas}


def dia_uno(bd, id_itinerario):
    return bd(
        "SELECT p.nombre, da.orden_secuencia, TIME_FORMAT(da.hora_inicio_prevista, '%%H:%%i') AS inicio "
        "FROM DIA_ACT da JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
        "JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
        "WHERE da.id_itinerario = %s AND da.fecha = CURDATE() + INTERVAL 7 DAY ORDER BY da.orden_secuencia",
        (id_itinerario,))


def hacer_grupal(bd, id_itinerario):
    ana = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test'")[0]["id_usuario"]
    pedro = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'pedro@voyage.test'")[0]["id_usuario"]
    bd("INSERT INTO GRUPO_VIAJE (nombre_grupo, codigo_invitacion, id_itinerario) VALUES ('Rosario con amigas', 'VYG-PRUEBA1', %s)",
       (id_itinerario,))
    id_grupo = bd("SELECT id_grupo FROM GRUPO_VIAJE")[0]["id_grupo"]
    bd("INSERT INTO GRUPOS_USUARIO (id_grupo, id_usuario, id_usuario_creador) VALUES (%s, %s, %s), (%s, %s, %s)",
       (id_grupo, ana, ana, id_grupo, pedro, ana))
    return pedro


def test_ver_itinerario_confirmado(cliente, entrar, bd):
    id_itinerario, _ = demo(bd)
    respuesta = cliente.get(f"/itinerarios/{id_itinerario}", headers=entrar("ana@voyage.test")).json()
    assert respuesta["ciudad"] == "Rosario"
    assert respuesta["puede_modificar"] is True
    assert [a["nombre"] for a in respuesta["dias"][0]["actividades"]] == ["Museo Castagnino", "Bar El Cairo", "Café de la Bolsa"]
    assert respuesta["dias"][0]["actividades"][0]["traslado"] is None
    assert respuesta["dias"][0]["actividades"][1]["traslado"]["km"] > 0


def test_no_se_ve_un_itinerario_ajeno(cliente, entrar, bd):
    id_itinerario, _ = demo(bd)
    respuesta = cliente.get(f"/itinerarios/{id_itinerario}", headers=entrar("pedro@voyage.test"))
    assert respuesta.status_code == 404


def test_solo_viajeros(cliente, entrar, bd):
    id_itinerario, _ = demo(bd)
    assert cliente.get(f"/itinerarios/{id_itinerario}", headers=entrar("carla@voyage.test")).status_code == 403


def test_mover_de_horario_reordena_y_recalcula(cliente, entrar, bd):
    id_itinerario, actividades = demo(bd)
    antes = bd("SELECT tiempo_total_traslado FROM DIA_ITINERARIO WHERE dia = 1")[0]["tiempo_total_traslado"]
    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Café de la Bolsa']}/mover",
                             headers=entrar("ana@voyage.test"), json={"hora_inicio": "08:30"})
    assert respuesta.status_code == 200
    assert respuesta.json()["mensaje"] == "Actividad movida"
    assert dia_uno(bd, id_itinerario) == [
        {"nombre": "Café de la Bolsa", "orden_secuencia": 1, "inicio": "08:30"},
        {"nombre": "Museo Castagnino", "orden_secuencia": 2, "inicio": "10:00"},
        {"nombre": "Bar El Cairo", "orden_secuencia": 3, "inicio": "12:00"},
    ]
    despues = bd("SELECT tiempo_total_traslado, distancia_total_recorrida FROM DIA_ITINERARIO WHERE dia = 1")[0]
    assert despues["tiempo_total_traslado"] != antes
    assert respuesta.json()["dia"]["tiempo_total_traslado"] == despues["tiempo_total_traslado"]
    fin = bd("SELECT TIME_FORMAT(hora_fin_prevista, '%%H:%%i') AS fin FROM DIA_ACT WHERE id_actividad = %s",
             (actividades["Café de la Bolsa"],))[0]["fin"]
    assert fin == "09:30"


def test_3a_superposicion_con_otra_actividad(cliente, entrar, bd):
    id_itinerario, actividades = demo(bd)
    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Café de la Bolsa']}/mover",
                             headers=entrar("ana@voyage.test"), json={"hora_inicio": "12:30"})
    assert respuesta.status_code == 409
    detalle = respuesta.json()["detail"]
    assert detalle["mensaje"] == "Conflicto de horario con otra actividad"
    assert detalle["detalle"] == "Bar El Cairo (12:00 – 13:30)"
    assert len(detalle["opciones"]) == 3
    assert "13:30" in detalle["opciones"]
    assert dia_uno(bd, id_itinerario)[2] == {"nombre": "Café de la Bolsa", "orden_secuencia": 3, "inicio": "16:00"}


def test_3a_local_cerrado(cliente, entrar, bd):
    id_itinerario, actividades = demo(bd)
    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Bodega del Puerto']}/mover",
                             headers=entrar("ana@voyage.test"), json={"hora_inicio": "10:00"})
    detalle = respuesta.json()["detail"]
    assert detalle["mensaje"] == "Local cerrado en ese horario"
    assert detalle["detalle"] == "Bodega del Puerto abre de 17:00 a 23:30"
    assert detalle["opciones"] == ["17:00", "17:15", "17:30"]


def test_no_puede_pasar_la_medianoche(cliente, entrar, bd):
    id_itinerario, actividades = demo(bd)
    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Bar El Cairo']}/mover",
                             headers=entrar("ana@voyage.test"), json={"hora_inicio": "23:00"})
    assert respuesta.json()["detail"]["codigo"] == "hora"
    invalida = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Bar El Cairo']}/mover",
                            headers=entrar("ana@voyage.test"), json={"hora_inicio": "25:00"})
    assert invalida.status_code == 422


def test_eliminar_actividad(cliente, entrar, bd):
    id_itinerario, actividades = demo(bd)
    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Bar El Cairo']}/eliminar",
                             headers=entrar("ana@voyage.test"))
    assert respuesta.json()["mensaje"] == "Actividad eliminada"
    assert dia_uno(bd, id_itinerario) == [
        {"nombre": "Museo Castagnino", "orden_secuencia": 1, "inicio": "10:00"},
        {"nombre": "Café de la Bolsa", "orden_secuencia": 2, "inicio": "16:00"},
    ]
    assert len(respuesta.json()["dia"]["actividades"]) == 2
    assert bd("SELECT id_actividad FROM ACTIVIDADES WHERE id_actividad = %s", (actividades["Bar El Cairo"],))


def test_2a_votacion_abierta(cliente, entrar, bd):
    id_itinerario, actividades = demo(bd)
    bd("UPDATE DIA_ACT SET estado = 'En votación' WHERE id_actividad = %s", (actividades["Bar El Cairo"],))
    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Bar El Cairo']}/eliminar",
                             headers=entrar("ana@voyage.test"))
    assert respuesta.status_code == 409
    assert respuesta.json()["detail"]["codigo"] == "2.a"
    assert len(dia_uno(bd, id_itinerario)) == 3


def test_viaje_finalizado_no_se_modifica(cliente, entrar, bd):
    id_itinerario, actividades = demo(bd)
    bd("UPDATE ITINERARIOS SET fecha_fin = %s", (date.today() - timedelta(days=1),))
    cabecera = entrar("ana@voyage.test")
    assert cliente.get(f"/itinerarios/{id_itinerario}", headers=cabecera).json()["puede_modificar"] is False
    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Bar El Cairo']}/eliminar", headers=cabecera)
    assert respuesta.status_code == 403
    assert respuesta.json()["detail"]["mensaje"] == "El viaje ya finalizó y no puede modificarse"


def test_grupal_solo_el_creador_y_notifica(cliente, entrar, bd):
    id_itinerario, actividades = demo(bd)
    pedro = hacer_grupal(bd, id_itinerario)
    cabecera_pedro = entrar("pedro@voyage.test")
    assert cliente.get(f"/itinerarios/{id_itinerario}", headers=cabecera_pedro).json()["puede_modificar"] is False
    intento = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Bar El Cairo']}/eliminar", headers=cabecera_pedro)
    assert intento.json()["detail"]["mensaje"] == "Solo el creador del grupo puede modificar el itinerario"

    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Café de la Bolsa']}/mover",
                             headers=entrar("ana@voyage.test"), json={"hora_inicio": "18:00"})
    assert respuesta.json()["notificados"] == 1
    aviso = bd("SELECT titulo, mensaje, destino FROM NOTIFICACIONES WHERE id_usuario = %s", (pedro,))
    assert aviso[0]["titulo"] == "Cambios en Rosario con amigas"
    assert aviso[0]["destino"] == f"itinerario:{id_itinerario}"
    assert aviso[0]["mensaje"].startswith("Café de la Bolsa pasó a las 18:00")


def test_grupal_respeta_la_configuracion(cliente, entrar, bd):
    id_itinerario, actividades = demo(bd)
    pedro = hacer_grupal(bd, id_itinerario)
    tipo = bd("SELECT id_tipo FROM TIPOS_NOTIFICACION WHERE nombre = 'Cambios en el itinerario'")[0]["id_tipo"]
    bd("INSERT INTO CONFIG_NOTIF (id_usuario, id_tipo, activa) VALUES (%s, %s, FALSE)", (pedro, tipo))
    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/actividades/{actividades['Bar El Cairo']}/eliminar",
                             headers=entrar("ana@voyage.test"))
    assert respuesta.json()["notificados"] == 0
    assert bd("SELECT * FROM NOTIFICACIONES WHERE id_usuario = %s", (pedro,)) == []



def fecha_dia_uno(bd):
    return bd("SELECT fecha FROM DIA_ITINERARIO WHERE dia = 1")[0]["fecha"].isoformat()


def id_poi(bd, nombre):
    return bd("SELECT id_poi FROM PUNTO_DE_INTERES WHERE nombre = %s", (nombre,))[0]["id_poi"]


def test_lugares_para_agregar(cliente, entrar, bd):
    id_itinerario, _ = demo(bd)
    cabecera = entrar("ana@voyage.test")
    lugares = cliente.get(f"/itinerarios/{id_itinerario}/dias/{fecha_dia_uno(bd)}/lugares", headers=cabecera).json()
    assert [l["nombre"] for l in lugares] == ["Bodega del Puerto"]
    assert lugares[0]["horario"] == "Abre de 17:00 a 23:30"
    assert lugares[0]["duracion"] == 60
    assert cliente.get(f"/itinerarios/{id_itinerario}/dias/{fecha_dia_uno(bd)}/lugares?texto=%25", headers=cabecera).json() == []


def test_agregar_actividad(cliente, entrar, bd):
    id_itinerario, _ = demo(bd)
    respuesta = cliente.post(f"/itinerarios/{id_itinerario}/dias/{fecha_dia_uno(bd)}/actividades",
                             headers=entrar("ana@voyage.test"),
                             json={"id_poi": id_poi(bd, "Bodega del Puerto"), "hora_inicio": "18:00"})
    assert respuesta.status_code == 200
    assert respuesta.json()["mensaje"] == "Actividad agregada"
    assert dia_uno(bd, id_itinerario)[3] == {"nombre": "Bodega del Puerto", "orden_secuencia": 4, "inicio": "18:00"}
    assert len(respuesta.json()["dia"]["actividades"]) == 4
    assert respuesta.json()["dia"]["actividades"][3]["hora_fin_prevista"] == "19:00"


def test_agregar_3a_conflicto_y_cerrado(cliente, entrar, bd):
    id_itinerario, _ = demo(bd)
    cabecera = entrar("ana@voyage.test")
    url = f"/itinerarios/{id_itinerario}/dias/{fecha_dia_uno(bd)}/actividades"
    bodega = id_poi(bd, "Bodega del Puerto")
    choca = cliente.post(url, headers=cabecera, json={"id_poi": bodega, "hora_inicio": "16:30"}).json()["detail"]
    assert choca["detalle"] == "Café de la Bolsa (16:00 – 17:00)"
    cerrado = cliente.post(url, headers=cabecera, json={"id_poi": bodega, "hora_inicio": "14:00"}).json()["detail"]
    assert cerrado["mensaje"] == "Local cerrado en ese horario"
    assert cerrado["opciones"] == ["17:00", "17:15", "17:30"]
    assert len(dia_uno(bd, id_itinerario)) == 3


def test_agregar_lugar_invalido(cliente, entrar, bd):
    id_itinerario, _ = demo(bd)
    cabecera = entrar("ana@voyage.test")
    url = f"/itinerarios/{id_itinerario}/dias/{fecha_dia_uno(bd)}/actividades"
    repetido = cliente.post(url, headers=cabecera, json={"id_poi": id_poi(bd, "Bar El Cairo"), "hora_inicio": "18:00"})
    assert repetido.json()["detail"]["mensaje"] == "Ese lugar ya está en el día"
    inexistente = cliente.post(url, headers=cabecera, json={"id_poi": 999999, "hora_inicio": "18:00"})
    assert inexistente.json()["detail"]["codigo"] == "lugar"
    otro_dia = cliente.post(f"/itinerarios/{id_itinerario}/dias/2020-01-01/actividades", headers=cabecera,
                            json={"id_poi": id_poi(bd, "Bodega del Puerto"), "hora_inicio": "18:00"})
    assert otro_dia.status_code == 404


def test_agregar_en_grupal_notifica(cliente, entrar, bd):
    id_itinerario, _ = demo(bd)
    pedro = hacer_grupal(bd, id_itinerario)
    url = f"/itinerarios/{id_itinerario}/dias/{fecha_dia_uno(bd)}/actividades"
    datos = {"id_poi": id_poi(bd, "Bodega del Puerto"), "hora_inicio": "18:00"}
    assert cliente.post(url, headers=entrar("pedro@voyage.test"), json=datos).status_code == 403
    respuesta = cliente.post(url, headers=entrar("ana@voyage.test"), json=datos)
    assert respuesta.json()["notificados"] == 1
    assert bd("SELECT mensaje FROM NOTIFICACIONES WHERE id_usuario = %s", (pedro,))[0]["mensaje"].startswith("Se agregó Bodega del Puerto")