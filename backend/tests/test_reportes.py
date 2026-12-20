from tests.test_canjes import con_promocion
from tests.test_comercios import CUIT

MOTIVO = "El comercio no aceptó el código"


def url(id_promocion):
    return f"/promociones/{CUIT}/{id_promocion}/reporte"


def reportar(cliente, entrar, id_promocion, mail="ana@voyage.test", **datos):
    return cliente.post(url(id_promocion), headers=entrar(mail), json={"motivo": MOTIVO, **datos})


def notificaciones_admin(bd):
    return bd("SELECT n.titulo, n.mensaje FROM NOTIFICACIONES n JOIN USUARIOS u ON u.id_usuario = n.id_usuario "
              "JOIN TIPOS_NOTIFICACION t ON t.id_tipo = n.id_tipo "
              "WHERE u.mail = 'andres@voyage.test' AND t.nombre = 'Promociones reportadas'")


def test_paso_1_formulario_con_motivos(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    formulario = cliente.get(url(id_promocion), headers=entrar("ana@voyage.test")).json()
    assert formulario["titulo_promo"] == "20% off en tu cena"
    assert formulario["nombre_local"] == "Bar El Cairo"
    assert formulario["motivos"] == [MOTIVO, "El descuento no era el anunciado", "El local estaba cerrado", "Otro motivo"]


def test_paso_2_registra_el_reporte_pendiente(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    respuesta = reportar(cliente, entrar, id_promocion, comentario="  Me dijeron que ya no estaba vigente  ")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["motivo"] == MOTIVO
    assert datos["nombre_local"] == "Bar El Cairo"
    assert "48 horas" in datos["mensaje"]
    reporte = bd("SELECT * FROM REPORTES_PROMOCION")[0]
    assert reporte["id_reporte"] == datos["id_reporte"]
    assert reporte["estado"] == "Pendiente"
    assert reporte["comentario"] == "Me dijeron que ya no estaba vigente"
    assert reporte["cuit"] == CUIT


def test_1a_ya_reporto_la_promocion(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    id_reporte = reportar(cliente, entrar, id_promocion).json()["id_reporte"]
    formulario = cliente.get(url(id_promocion), headers=entrar("ana@voyage.test"))
    assert formulario.status_code == 409
    assert formulario.json()["detail"]["opciones"] == {"id_reporte": id_reporte, "estado": "Pendiente"}
    otra_vez = reportar(cliente, entrar, id_promocion, motivo="Otro motivo")
    assert otra_vez.status_code == 409
    assert otra_vez.json()["detail"]["mensaje"] == "Ya reportaste esta promoción"
    assert len(bd("SELECT * FROM REPORTES_PROMOCION")) == 1


def test_2a_sin_motivo(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    respuesta = cliente.post(url(id_promocion), headers=entrar("ana@voyage.test"), json={"comentario": "hola"})
    assert respuesta.status_code == 400
    assert respuesta.json()["detail"]["mensaje"] == "Debe seleccionar un motivo"
    assert bd("SELECT * FROM REPORTES_PROMOCION") == []


def test_motivo_inventado_y_comentario_largo(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    assert reportar(cliente, entrar, id_promocion, motivo="Cualquier cosa").json()["detail"]["codigo"] == "motivo"
    assert reportar(cliente, entrar, id_promocion, comentario="a" * 501).json()["detail"]["codigo"] == "comentario"
    assert bd("SELECT * FROM REPORTES_PROMOCION") == []


def test_promocion_inexistente_y_solo_viajeros(cliente, entrar, bd):
    cabecera_comercio, id_promocion = con_promocion(cliente, entrar, bd)
    assert reportar(cliente, entrar, 999).status_code == 404
    assert cliente.get(f"/promociones/cualquiera/{id_promocion}/reporte", headers=entrar("ana@voyage.test")).status_code == 422
    assert cliente.post(url(id_promocion), headers=cabecera_comercio, json={"motivo": MOTIVO}).status_code == 403


def test_3a_al_tercer_reporte_avisa_a_los_administradores(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    reportar(cliente, entrar, id_promocion, "ana@voyage.test")
    reportar(cliente, entrar, id_promocion, "pedro@voyage.test")
    assert notificaciones_admin(bd) == []
    reportar(cliente, entrar, id_promocion, "sofia@voyage.test")
    avisos = notificaciones_admin(bd)
    assert len(avisos) == 1
    assert avisos[0]["titulo"] == "Promoción con 3 reportes"
    assert "Bar El Cairo" in avisos[0]["mensaje"]
    assert bd("SELECT destino FROM NOTIFICACIONES WHERE titulo = 'Promoción con 3 reportes'")[0]["destino"] == f"promocion:{CUIT}:{id_promocion}"
    reportar(cliente, entrar, id_promocion, "victor@voyage.test")
    assert len(notificaciones_admin(bd)) == 1


def test_3a1a_administrador_con_aviso_desactivado(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    bd("INSERT INTO CONFIG_NOTIF (id_usuario, id_tipo, activa) "
       "SELECT u.id_usuario, t.id_tipo, FALSE FROM USUARIOS u, TIPOS_NOTIFICACION t "
       "WHERE u.mail = 'andres@voyage.test' AND t.nombre = 'Promociones reportadas' AND t.destinatario = 'Administrador'")
    for mail in ("ana@voyage.test", "pedro@voyage.test", "sofia@voyage.test"):
        assert reportar(cliente, entrar, id_promocion, mail).status_code == 200
    assert notificaciones_admin(bd) == []