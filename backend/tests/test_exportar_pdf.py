import re

from tests.test_compartir_itinerario import itinerario_de_ana
from tests.test_proponer_actividad import viaje_grupal_confirmado
from tests.test_unirse_viaje import crear_grupo


def hacer_premium(bd, mail, estado="Activa", dias=30):
    bd("INSERT INTO SUSCRIPCIONES (fecha_vencimiento, fecha_inicio, estado_suscripcion, id_usuario, id_plan) "
       "SELECT DATE_ADD(CURDATE(), INTERVAL %s DAY), CURDATE(), %s, u.id_usuario, p.id_plan "
       "FROM USUARIOS u, PLANES p WHERE u.mail = %s AND p.nombre = 'Suscripción mensual'", (dias, estado, mail))


def exportar(cliente, entrar, id_itinerario, mail="ana@voyage.test"):
    return cliente.get(f"/itinerarios/{id_itinerario}/pdf", headers=entrar(mail))


def texto_del_pdf(contenido):
    return contenido.decode("latin-1")


def test_paso_1_genera_el_pdf_con_los_datos_del_itinerario(cliente, entrar, bd):
    hacer_premium(bd, "ana@voyage.test")
    respuesta = exportar(cliente, entrar, itinerario_de_ana(bd))
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.headers["content-type"] == "application/pdf"
    assert respuesta.headers["content-disposition"] == 'attachment; filename="itinerario-rosario.pdf"'
    assert respuesta.content.startswith(b"%PDF")
    texto = texto_del_pdf(respuesta.content)
    assert "Rosario" in texto and "Individual" in texto
    assert "Museo Castagnino" in texto and "HORA" in texto


def test_1a_plan_basico_no_puede_exportar(cliente, entrar, bd):
    respuesta = exportar(cliente, entrar, itinerario_de_ana(bd))
    assert respuesta.status_code == 403
    assert respuesta.json()["detail"] == {
        "codigo": "1.a",
        "mensaje": "Exportar a PDF es una funcionalidad Premium",
        "opciones": ["Iniciar prueba gratuita", "Contratar Plan Premium"],
    }


def test_rn36_cancelada_sin_vencer_sigue_siendo_premium(cliente, entrar, bd):
    hacer_premium(bd, "ana@voyage.test", estado="Cancelada", dias=5)
    assert exportar(cliente, entrar, itinerario_de_ana(bd)).status_code == 200
    bd("UPDATE SUSCRIPCIONES SET fecha_vencimiento = DATE_SUB(CURDATE(), INTERVAL 1 DAY) WHERE estado_suscripcion = 'Cancelada'")
    assert exportar(cliente, entrar, itinerario_de_ana(bd)).status_code == 403


def test_integrante_premium_exporta_el_grupal(cliente, entrar, bd):
    id_itinerario = viaje_grupal_confirmado(cliente, entrar, bd)
    respuesta = exportar(cliente, entrar, id_itinerario, mail="pedro@voyage.test")
    assert respuesta.status_code == 200
    assert "Grupal" in texto_del_pdf(respuesta.content)
    assert exportar(cliente, entrar, id_itinerario).status_code == 403


def test_precondiciones(cliente, entrar, bd):
    id_itinerario = itinerario_de_ana(bd)
    assert exportar(cliente, entrar, id_itinerario, mail="pedro@voyage.test").status_code == 404
    assert cliente.get(f"/itinerarios/{id_itinerario}/pdf").status_code == 401
    grupo = crear_grupo(cliente, entrar, bd)
    pendiente = bd("SELECT id_itinerario FROM GRUPO_VIAJE WHERE id_grupo = %s", (grupo["id_grupo"],))[0]["id_itinerario"]
    assert exportar(cliente, entrar, pendiente, mail="pedro@voyage.test").status_code == 409


def test_itinerario_largo_ocupa_varias_paginas(cliente, entrar, bd):
    hacer_premium(bd, "ana@voyage.test")
    id_itinerario = itinerario_de_ana(bd)
    dias = bd("SELECT fecha FROM DIA_ITINERARIO WHERE id_itinerario = %s ORDER BY fecha", (id_itinerario,))
    actividad = bd("SELECT id_actividad FROM DIA_ACT WHERE id_itinerario = %s LIMIT 1", (id_itinerario,))[0]["id_actividad"]
    poi = bd("SELECT id_poi FROM ACTIVIDADES WHERE id_actividad = %s", (actividad,))[0]["id_poi"]
    for i in range(40):
        bd("INSERT INTO ACTIVIDADES (descripcion, id_poi) VALUES ('Extra', %s)", (poi,))
        nueva = bd("SELECT MAX(id_actividad) AS id FROM ACTIVIDADES")[0]["id"]
        bd("INSERT INTO DIA_ACT (id_itinerario, fecha, id_actividad, orden_secuencia, hora_inicio_prevista, hora_fin_prevista) "
           "VALUES (%s, %s, %s, %s, '23:00', '23:30')", (id_itinerario, dias[i % len(dias)]["fecha"], nueva, 100 + i))
    respuesta = exportar(cliente, entrar, id_itinerario)
    assert respuesta.status_code == 200
    assert int(re.search(rb"/Count (\d+)", respuesta.content).group(1)) >= 2