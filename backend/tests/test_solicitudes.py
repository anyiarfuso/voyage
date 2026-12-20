from datetime import date, timedelta

from app import config
from tests.test_comercios import CUIT, solicitud


def pedir_alta(cliente, entrar, bd, **cambios):
    respuesta = cliente.post("/comercios/alta", headers=entrar("carla@voyage.test"), json=solicitud(bd, **cambios))
    assert respuesta.status_code == 200, respuesta.text


def test_solo_el_administrador_ve_las_solicitudes(cliente, entrar):
    assert cliente.get("/admin/solicitudes", headers=entrar("ana@voyage.test")).status_code == 403
    assert cliente.get("/admin/solicitudes", headers=entrar("carla@voyage.test")).status_code == 403
    assert cliente.get("/admin/solicitudes").status_code == 401


def test_listado_de_pendientes(cliente, entrar, bd):
    pedir_alta(cliente, entrar, bd)
    datos = cliente.get("/admin/solicitudes", headers=entrar("andres@voyage.test")).json()
    assert datos["pendientes"] == 1
    fila = datos["solicitudes"][0]
    assert fila["cuit"] == CUIT
    assert fila["nombre_categoria_com"] == "Gastronomía"
    assert fila["nombre_plan"] == "Plan Comercio Aliado"
    assert fila["estado_pago"] == "Aprobado"
    assert fila["fecha_aceptacion_contrato"]


def test_1a_sin_solicitudes_pendientes(cliente, entrar):
    datos = cliente.get("/admin/solicitudes", headers=entrar("andres@voyage.test")).json()
    assert datos["solicitudes"] == []
    assert datos["mensaje"] == "No hay solicitudes pendientes de revisión"


def test_las_altas_con_pago_pendiente_no_llegan(cliente, entrar, bd, monkeypatch):
    monkeypatch.setattr(config, "PAGO_SIMULADO", "Pendiente")
    pedir_alta(cliente, entrar, bd)
    assert cliente.get("/admin/solicitudes", headers=entrar("andres@voyage.test")).json()["solicitudes"] == []


def test_1b_buscar_por_razon_social_o_cuit_y_filtrar(cliente, entrar, bd):
    pedir_alta(cliente, entrar, bd)
    cabecera = entrar("andres@voyage.test")
    por_nombre = cliente.get("/admin/solicitudes", params={"texto": "cairo"}, headers=cabecera).json()
    por_cuit = cliente.get("/admin/solicitudes", params={"texto": "30512345677"}, headers=cabecera).json()
    otro = cliente.get("/admin/solicitudes", params={"texto": "tortoni"}, headers=cabecera).json()
    aprobadas = cliente.get("/admin/solicitudes", params={"estado": "Aprobada"}, headers=cabecera).json()
    assert len(por_nombre["solicitudes"]) == 1
    assert len(por_cuit["solicitudes"]) == 1
    assert otro["mensaje"] == "No hay solicitudes que coincidan con la búsqueda"
    assert aprobadas["solicitudes"] == []


def test_detalle_de_la_solicitud(cliente, entrar, bd):
    pedir_alta(cliente, entrar, bd)
    detalle = cliente.get(f"/admin/solicitudes/{CUIT}", headers=entrar("andres@voyage.test")).json()
    assert detalle["razon_social"] == "El Cairo S.A."
    assert detalle["direccion_fisica"] == "Santa Fe 1102, Rosario"
    assert detalle["precio"] == 45.0
    assert detalle["acepta_contrato"] is True
    assert detalle["responsable"] == "Carla Comercio"
    assert cliente.get("/admin/solicitudes/30-99999999-9", headers=entrar("andres@voyage.test")).status_code == 404
    assert cliente.get("/admin/solicitudes/cualquiera", headers=entrar("andres@voyage.test")).status_code == 404


def test_aprobar_activa_la_suscripcion_y_avisa(cliente, entrar, bd, correos):
    pedir_alta(cliente, entrar, bd)
    respuesta = cliente.post(f"/admin/solicitudes/{CUIT}/aprobar", headers=entrar("andres@voyage.test"))
    assert respuesta.status_code == 200
    comercio = bd("SELECT * FROM COMERCIOS_ALIADOS")[0]
    andres = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'andres@voyage.test'")[0]["id_usuario"]
    assert comercio["estado_solicitud"] == "Aprobada"
    assert comercio["resultado"] == "Aprobada"
    assert comercio["id_admin_revisor"] == andres
    assert comercio["fecha_revision"] is not None
    suscripcion = bd("SELECT * FROM SUSCRIPCION_COMERCIO")[0]
    assert suscripcion["estado"] == "Activa"
    assert suscripcion["fecha_inicio"] == date.today()
    assert suscripcion["fecha_vencimiento"] == date.today() + timedelta(days=30)
    aviso = bd("SELECT n.titulo, n.mensaje, n.destino, u.mail FROM NOTIFICACIONES n JOIN USUARIOS u ON u.id_usuario = n.id_usuario")
    assert aviso == [{"titulo": "Solicitud de alta aprobada", "mensaje": "El Cairo S.A.: Aprobada", "destino": "comercio:panel", "mail": "carla@voyage.test"}]
    assert bd("SELECT destino FROM NOTIFICACIONES")[0]["destino"] == "comercio:panel"
    assert correos[-1]["mail"] == "carla@voyage.test"


def test_no_se_puede_revisar_dos_veces(cliente, entrar, bd):
    pedir_alta(cliente, entrar, bd)
    cabecera = entrar("andres@voyage.test")
    cliente.post(f"/admin/solicitudes/{CUIT}/aprobar", headers=cabecera)
    assert cliente.post(f"/admin/solicitudes/{CUIT}/aprobar", headers=cabecera).status_code == 409
    assert cliente.post(f"/admin/solicitudes/{CUIT}/rechazar", headers=cabecera, json={"motivo": "x"}).status_code == 409


def test_3a1a_rechazar_sin_motivo(cliente, entrar, bd):
    pedir_alta(cliente, entrar, bd)
    respuesta = cliente.post(f"/admin/solicitudes/{CUIT}/rechazar", headers=entrar("andres@voyage.test"), json={"motivo": "   "})
    assert respuesta.status_code == 400
    assert respuesta.json()["detail"]["mensaje"] == "El motivo de rechazo es obligatorio"
    assert bd("SELECT estado_solicitud FROM COMERCIOS_ALIADOS")[0]["estado_solicitud"] == "Pendiente de revisión"


def test_3a_rechazar_cancela_reintegra_y_avisa_con_el_motivo(cliente, entrar, bd, correos):
    pedir_alta(cliente, entrar, bd)
    respuesta = cliente.post(f"/admin/solicitudes/{CUIT}/rechazar", headers=entrar("andres@voyage.test"),
                             json={"motivo": "El CUIT no corresponde al local"})
    assert respuesta.json()["estado_pago"] == "Reintegrado"
    comercio = bd("SELECT * FROM COMERCIOS_ALIADOS")[0]
    assert comercio["estado_solicitud"] == "Rechazada"
    assert comercio["motivo_rechazo"] == "El CUIT no corresponde al local"
    assert bd("SELECT estado FROM SUSCRIPCION_COMERCIO")[0]["estado"] == "Cancelada"
    assert bd("SELECT estado_pago FROM PAGO_COMERCIO")[0]["estado_pago"] == "Reintegrado"
    assert bd("SELECT mensaje FROM NOTIFICACIONES")[0]["mensaje"] == "El Cairo S.A.: Rechazada. Motivo: El CUIT no corresponde al local"
    assert "El CUIT no corresponde al local" in correos[-1]["cuerpo"]


def test_3a3a_error_en_el_reintegro(cliente, entrar, bd, monkeypatch):
    pedir_alta(cliente, entrar, bd)
    monkeypatch.setattr(config, "REINTEGRO_SIMULADO", "Error")
    respuesta = cliente.post(f"/admin/solicitudes/{CUIT}/rechazar", headers=entrar("andres@voyage.test"), json={"motivo": "Datos falsos"})
    assert respuesta.json()["estado_pago"] == "Reintegro pendiente"
    assert bd("SELECT estado_pago FROM PAGO_COMERCIO")[0]["estado_pago"] == "Reintegro pendiente"
    assert bd("SELECT * FROM NOTIFICACIONES") == []


def test_el_aviso_respeta_la_configuracion_del_comercio(cliente, entrar, bd):
    pedir_alta(cliente, entrar, bd)
    tipo = bd("SELECT id_tipo FROM TIPOS_NOTIFICACION WHERE nombre = 'Respuesta de Vyntex'")[0]["id_tipo"]
    cliente.put(f"/notificaciones/configuracion/{tipo}", headers=entrar("carla@voyage.test"), json={"activa": False})
    cliente.post(f"/admin/solicitudes/{CUIT}/aprobar", headers=entrar("andres@voyage.test"))
    assert bd("SELECT * FROM NOTIFICACIONES") == []


def test_un_local_rechazado_queda_libre(cliente, entrar, bd):
    pedir_alta(cliente, entrar, bd)
    cliente.post(f"/admin/solicitudes/{CUIT}/rechazar", headers=entrar("andres@voyage.test"), json={"motivo": "Datos falsos"})
    bd("INSERT INTO USUARIOS (nombre_completo, contrasenia, mail, estado_usuario, rol) "
       "SELECT 'Otro Comercio', contrasenia, 'otro@voyage.test', 'Activo', 'Comercio' FROM USUARIOS WHERE mail = 'carla@voyage.test'")
    local = bd("SELECT id_poi FROM PUNTO_DE_INTERES WHERE nombre = 'Bar El Cairo'")[0]["id_poi"]
    assert cliente.get(f"/comercios/locales/{local}", headers=entrar("otro@voyage.test")).status_code == 200