from datetime import date, datetime, timedelta

from app.servicios_externos.api_clima import ApiClima
from app.tareas_diarias import ejecutar_tareas
from tests.test_canjes import con_promocion, pedir_codigo


def avisos(bd, mail, tipo):
    return bd("SELECT n.titulo, n.mensaje, n.destino FROM NOTIFICACIONES n "
              "JOIN USUARIOS u ON u.id_usuario = n.id_usuario JOIN TIPOS_NOTIFICACION t ON t.id_tipo = n.id_tipo "
              "WHERE u.mail = %s AND t.nombre = %s", (mail, tipo))


def viaje_de_ana(bd, empieza_en):
    id_itinerario = bd("SELECT i.id_itinerario FROM ITINERARIOS i JOIN USUARIOS u ON u.id_usuario = i.id_usuario_creador "
                       "WHERE u.mail = 'ana@voyage.test' ORDER BY i.id_itinerario LIMIT 1")[0]["id_itinerario"]
    inicio = date.today() + timedelta(days=empieza_en)
    bd("UPDATE ITINERARIOS SET estado = 'Confirmado', fecha_inicio = %s, fecha_fin = %s WHERE id_itinerario = %s",
       (inicio, inicio + timedelta(days=4), id_itinerario))
    return id_itinerario


def apagar(bd, mail, tipo, destinatario):
    bd("INSERT INTO CONFIG_NOTIF (id_usuario, id_tipo, activa) "
       "SELECT u.id_usuario, t.id_tipo, FALSE FROM USUARIOS u, TIPOS_NOTIFICACION t "
       "WHERE u.mail = %s AND t.nombre = %s AND t.destinatario = %s "
       "ON DUPLICATE KEY UPDATE activa = FALSE", (mail, tipo, destinatario))


def test_el_comercio_se_entera_de_cada_canje_validado(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    assert cliente.post("/comercios/canjes/validar", headers=cabecera, json={"codigo": codigo}).status_code == 200
    aviso = avisos(bd, "carla@voyage.test", "Cada canje validado")
    assert len(aviso) == 1
    assert aviso[0]["mensaje"].startswith(codigo)
    assert aviso[0]["destino"] == "comercio:canjes"


def test_no_avisa_el_canje_si_el_comercio_lo_apago(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    apagar(bd, "carla@voyage.test", "Cada canje validado", "Comercio")
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    cliente.post("/comercios/canjes/validar", headers=cabecera, json={"codigo": codigo})
    assert avisos(bd, "carla@voyage.test", "Cada canje validado") == []


def test_recordatorio_el_dia_antes_y_una_sola_vez(bd):
    id_itinerario = viaje_de_ana(bd, 1)
    ejecutar_tareas()
    ejecutar_tareas()
    aviso = avisos(bd, "ana@voyage.test", "Recordatorio del viaje")
    assert len(aviso) == 1
    assert aviso[0]["destino"] == f"itinerario:{id_itinerario}"
    assert aviso[0]["mensaje"].startswith("Mañana arranca tu viaje a")


def test_no_recuerda_viajes_pendientes_ni_lejanos(bd):
    viaje_de_ana(bd, 5)
    ejecutar_tareas()
    assert avisos(bd, "ana@voyage.test", "Recordatorio del viaje") == []


def test_clima_antes_del_viaje_con_open_meteo(bd, clima):
    id_itinerario = viaje_de_ana(bd, 2)
    ejecutar_tareas()
    ejecutar_tareas()
    aviso = avisos(bd, "ana@voyage.test", "Clima en el destino")
    assert len(aviso) == 1
    assert aviso[0]["titulo"].startswith("Va a llover en")
    assert "30° / 18°, 80% de lluvia" in aviso[0]["mensaje"]
    assert aviso[0]["mensaje"].endswith("Datos: Open-Meteo.")
    assert aviso[0]["mensaje"].count("·") == 2
    assert aviso[0]["destino"] == f"clima:{id_itinerario}"


def test_si_falla_el_clima_las_demas_tareas_siguen(bd, monkeypatch):
    def falla(*args):
        raise ConnectionError("sin internet")
    monkeypatch.setattr(ApiClima, "pronostico", falla)
    viaje_de_ana(bd, 1)
    resultado = ejecutar_tareas()
    assert resultado["avisos_de_clima"] == 0
    assert len(avisos(bd, "ana@voyage.test", "Recordatorio del viaje")) == 1


def test_promocion_por_vencer_avisa_tres_dias_antes(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    bd("UPDATE PROMOCIONES SET estado = 'Activa', fecha_fin = %s WHERE id_promocion = %s",
       (date.today() + timedelta(days=3), id_promocion))
    ejecutar_tareas()
    ejecutar_tareas()
    aviso = avisos(bd, "carla@voyage.test", "Promociones por vencer")
    assert len(aviso) == 1
    assert aviso[0]["destino"] == f"comercio:promocion:{id_promocion}"


def test_resumen_semanal_del_comercio(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion)
    ejecutar_tareas()
    ejecutar_tareas()
    aviso = avisos(bd, "carla@voyage.test", "Resumen semanal")
    assert len(aviso) == 1
    assert aviso[0]["mensaje"] == "En los últimos 7 días se generaron 1 códigos y se validaron 0."
    ejecutar_tareas(datetime.now() + timedelta(days=8))
    assert len(avisos(bd, "carla@voyage.test", "Resumen semanal")) == 2


def test_resumen_diario_del_administrador_por_correo(bd, correos):
    ejecutar_tareas()
    ejecutar_tareas()
    resumen = [c for c in correos if c["asunto"] == "Resumen diario de Voyage"]
    assert [c["mail"] for c in resumen] == ["andres@voyage.test"]
    assert "solicitudes de alta" in resumen[0]["cuerpo"]
    assert len(avisos(bd, "andres@voyage.test", "Resumen diario por correo")) == 1