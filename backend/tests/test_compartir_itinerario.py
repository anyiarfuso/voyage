from tests.test_proponer_actividad import viaje_grupal_confirmado
from tests.test_unirse_viaje import crear_grupo


def itinerario_de_ana(bd):
    return bd("SELECT i.id_itinerario FROM ITINERARIOS i JOIN USUARIOS u ON u.id_usuario = i.id_usuario_creador "
              "LEFT JOIN GRUPO_VIAJE g ON g.id_itinerario = i.id_itinerario "
              "WHERE u.mail = 'ana@voyage.test' AND i.estado = 'Confirmado' AND g.id_grupo IS NULL "
              "ORDER BY i.id_itinerario LIMIT 1")[0]["id_itinerario"]


def compartir(cliente, entrar, id_itinerario, mail="ana@voyage.test"):
    return cliente.post(f"/itinerarios/{id_itinerario}/compartir", headers=entrar(mail))


def codigo(respuesta):
    return respuesta.json()["enlace"].split("?itinerario=")[1]


def test_paso_1_y_1a_genera_el_enlace_una_sola_vez(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    primera = compartir(cliente, entrar, id_itinerario)
    assert primera.status_code == 200, primera.text
    datos = primera.json()
    assert datos["enlace"].startswith("http") and "?itinerario=" in datos["enlace"]
    assert datos["nombre_ciudad"] == "Rosario"
    assert datos["es_grupal"] is False and datos["aviso_grupo"] is None
    assert bd("SELECT enlace FROM ITINERARIOS WHERE id_itinerario = %s", (id_itinerario,))[0]["enlace"] == codigo(primera)
    assert compartir(cliente, entrar, id_itinerario).json()["enlace"] == datos["enlace"]


def test_1b_viaje_grupal_muestra_el_aviso_y_comparten_los_integrantes(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    de_ana = compartir(cliente, entrar, id_itinerario).json()
    de_pedro = compartir(cliente, entrar, id_itinerario, mail="pedro@voyage.test").json()
    assert de_ana["es_grupal"] is True
    assert de_ana["aviso_grupo"] == "Para que alguien se sume al grupo, compartí el código de invitación"
    assert de_ana["enlace"] == de_pedro["enlace"]


def test_precondiciones(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    assert compartir(cliente, entrar, id_itinerario, mail="sofia@voyage.test").status_code == 404
    assert cliente.post(f"/itinerarios/{id_itinerario}/compartir").status_code == 401
    grupo = crear_grupo(cliente, entrar, bd)
    pendiente = bd("SELECT id_itinerario FROM GRUPO_VIAJE WHERE id_grupo = %s", (grupo["id_grupo"],))[0]["id_itinerario"]
    respuesta = compartir(cliente, entrar, pendiente, mail="pedro@voyage.test")
    assert respuesta.status_code == 409
    assert bd("SELECT enlace FROM ITINERARIOS WHERE id_itinerario = %s", (pendiente,))[0]["enlace"] is None


def test_el_enlace_se_ve_sin_sesion_y_solo_lectura(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    respuesta = cliente.get(f"/compartido/{codigo(compartir(cliente, entrar, id_itinerario))}")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["ciudad"] == "Rosario" and datos["tipo"] == "Individual"
    assert datos["incluye_costos"] is False and datos["presupuesto_maximo"] is None
    actividad = datos["dias"][0]["actividades"][0]
    assert {"nombre", "hora_inicio_prevista", "hora_fin_prevista"} <= set(actividad)
    assert "id_actividad" not in actividad and "precio_estimado" not in actividad and "promociones" not in actividad
    assert "id_itinerario" not in datos


def test_paso_2_opciones_de_costos_y_promociones(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    enlace = codigo(compartir(cliente, entrar, id_itinerario))
    bd("UPDATE PUNTO_DE_INTERES SET precio_estimado = 18000 WHERE nombre = 'Museo Castagnino'")
    datos = cliente.get(f"/compartido/{enlace}", params={"costos": True, "promociones": True}).json()
    assert datos["incluye_costos"] is True and datos["incluye_promociones"] is True
    actividades = [a for d in datos["dias"] for a in d["actividades"]]
    assert all("precio_estimado" in a and "promociones" in a for a in actividades)
    assert any(a["precio_estimado"] == 18000 for a in actividades if a["nombre"] == "Museo Castagnino")


def test_enlace_invalido(cliente):
    assert cliente.get("/compartido/" + "x" * 22).status_code == 404
    assert cliente.get("/compartido/corto").status_code == 422
    assert cliente.get("/compartido/" + "a" * 20 + "%27OR%271").status_code in (404, 422)