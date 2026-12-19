from app.persistencia.notificacion_dao import NotificacionDao


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorNotificaciones:

    def __init__(self):
        self.notificacion_dao = NotificacionDao()

    def obtener_configuracion(self, id_usuario, rol):
        return self.notificacion_dao.get_configuracion(id_usuario, rol)

    def cambiar_configuracion(self, id_usuario, rol, id_tipo, activa):
        tipo = self.notificacion_dao.get_tipo(id_tipo)
        if tipo is None or tipo["destinatario"] != rol:
            raise ErrorCasoDeUso("tipo", "El tipo de notificación no existe")
        if not tipo["configurable"]:
            raise ErrorCasoDeUso("RN28", "Esta notificación no puede desactivarse")
        self.notificacion_dao.guardar(id_usuario, id_tipo, activa)
        return {"id_tipo": id_tipo, "activa": activa}