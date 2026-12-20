from app.persistencia.conexion import obtener_conexion


class BandejaDao:

    def listar(self, id_usuario, limite, salteo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) AS total, COALESCE(SUM(leida = FALSE), 0) AS no_leidas "
                    "FROM NOTIFICACIONES WHERE id_usuario = %s",
                    (id_usuario,),
                )
                cantidades = cursor.fetchone()
                cursor.execute(
                    "SELECT n.id_notificacion, n.titulo, n.mensaje, n.fecha_hora, n.leida, n.destino, t.nombre AS tipo "
                    "FROM NOTIFICACIONES n JOIN TIPOS_NOTIFICACION t ON t.id_tipo = n.id_tipo "
                    "WHERE n.id_usuario = %s ORDER BY n.fecha_hora DESC, n.id_notificacion DESC LIMIT %s OFFSET %s",
                    (id_usuario, limite, salteo),
                )
                return int(cantidades["total"]), int(cantidades["no_leidas"]), cursor.fetchall()
        finally:
            conexion.close()

    def no_leidas(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) AS cantidad FROM NOTIFICACIONES WHERE id_usuario = %s AND leida = FALSE",
                    (id_usuario,),
                )
                return cursor.fetchone()["cantidad"]
        finally:
            conexion.close()

    def marcar_leida(self, id_usuario, id_notificacion):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT leida FROM NOTIFICACIONES WHERE id_notificacion = %s AND id_usuario = %s",
                    (id_notificacion, id_usuario),
                )
                if cursor.fetchone() is None:
                    return False
                cursor.execute(
                    "UPDATE NOTIFICACIONES SET leida = TRUE WHERE id_notificacion = %s AND id_usuario = %s",
                    (id_notificacion, id_usuario),
                )
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def marcar_todas(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cantidad = cursor.execute(
                    "UPDATE NOTIFICACIONES SET leida = TRUE WHERE id_usuario = %s AND leida = FALSE",
                    (id_usuario,),
                )
            conexion.commit()
            return cantidad
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()