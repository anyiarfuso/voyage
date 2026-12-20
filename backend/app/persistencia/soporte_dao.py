from app.persistencia.conexion import obtener_conexion


class SoporteDao:

    def get_mail(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT mail, nombre_completo FROM USUARIOS WHERE id_usuario = %s", (id_usuario,))
                return cursor.fetchone()
        finally:
            conexion.close()

    def registrar_consulta(self, id_usuario, motivo, mensaje, adjunto, fecha, titulo, aviso):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO CONSULTAS_SOPORTE (motivo, mensaje, adjunto, fecha, estado, id_usuario) "
                    "VALUES (%s, %s, %s, %s, 'Pendiente', %s)",
                    (motivo, mensaje, adjunto, fecha, id_usuario),
                )
                id_consulta = cursor.lastrowid
                cursor.execute(
                    "SELECT id_tipo FROM TIPOS_NOTIFICACION "
                    "WHERE nombre = 'Mensajes de soporte' AND destinatario = 'Administrador'"
                )
                tipo = cursor.fetchone()
                if tipo is not None:
                    cursor.execute(
                        "SELECT u.id_usuario FROM USUARIOS u "
                        "LEFT JOIN CONFIG_NOTIF c ON c.id_usuario = u.id_usuario AND c.id_tipo = %s "
                        "WHERE u.rol = 'Administrador' AND u.estado_usuario = 'Activo' "
                        "AND COALESCE(c.activa, TRUE) = TRUE",
                        (tipo["id_tipo"],),
                    )
                    for admin in cursor.fetchall():
                        cursor.execute(
                            "INSERT INTO NOTIFICACIONES (titulo, mensaje, fecha_hora, leida, id_usuario, id_tipo, destino) "
                            "VALUES (%s, %s, %s, FALSE, %s, %s, %s)",
                            (titulo, aviso, fecha, admin["id_usuario"], tipo["id_tipo"], f"consulta:{id_consulta}"),
                        )
            conexion.commit()
            return id_consulta
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()