from app.persistencia.conexion import obtener_conexion


class NotificacionDao:

    def get_configuracion(self, id_usuario, rol):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT t.id_tipo, t.nombre, t.descripcion, COALESCE(c.activa, TRUE) AS activa "
                    "FROM TIPOS_NOTIFICACION t "
                    "LEFT JOIN CONFIG_NOTIF c ON c.id_tipo = t.id_tipo AND c.id_usuario = %s "
                    "WHERE t.destinatario = %s AND t.configurable = TRUE ORDER BY t.id_tipo",
                    (id_usuario, rol),
                )
                return [{**f, "activa": bool(f["activa"])} for f in cursor.fetchall()]
        finally:
            conexion.close()

    def get_tipo(self, id_tipo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_tipo, destinatario, configurable FROM TIPOS_NOTIFICACION WHERE id_tipo = %s",
                    (id_tipo,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def guardar(self, id_usuario, id_tipo, activa):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO CONFIG_NOTIF (id_usuario, id_tipo, activa) VALUES (%s, %s, %s) "
                    "ON DUPLICATE KEY UPDATE activa = %s",
                    (id_usuario, id_tipo, activa, activa),
                )
            conexion.commit()
        finally:
            conexion.close()