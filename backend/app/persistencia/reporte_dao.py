from app.persistencia.conexion import obtener_conexion

REPORTES_PARA_AVISAR = 3


class ReporteDao:

    def get_promocion(self, cuit, id_promocion):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT pr.cuit, pr.id_promocion, pr.titulo_promo, pr.tipo_beneficio, pr.porcentaje_descuento, "
                    "pr.monto_descuento, p.nombre AS nombre_local, ca.estado_solicitud "
                    "FROM PROMOCIONES pr JOIN COMERCIOS_ALIADOS ca ON ca.cuit = pr.cuit "
                    "JOIN PUNTO_DE_INTERES p ON p.id_poi = ca.id_poi "
                    "WHERE pr.cuit = %s AND pr.id_promocion = %s",
                    (cuit, id_promocion),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def get_reporte(self, id_usuario, cuit, id_promocion):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_reporte, estado FROM REPORTES_PROMOCION "
                    "WHERE id_usuario = %s AND cuit = %s AND id_promocion = %s LIMIT 1",
                    (id_usuario, cuit, id_promocion),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def registrar(self, id_usuario, cuit, id_promocion, motivo, comentario, fecha, titulo, aviso):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM PROMOCIONES WHERE cuit = %s AND id_promocion = %s FOR UPDATE",
                    (cuit, id_promocion),
                )
                cursor.execute(
                    "SELECT id_reporte, estado FROM REPORTES_PROMOCION "
                    "WHERE id_usuario = %s AND cuit = %s AND id_promocion = %s LIMIT 1",
                    (id_usuario, cuit, id_promocion),
                )
                existente = cursor.fetchone()
                if existente is not None:
                    conexion.commit()
                    return "existente", existente, None
                cursor.execute(
                    "INSERT INTO REPORTES_PROMOCION (fecha, estado, comentario, motivo, cuit, id_promocion, id_usuario) "
                    "VALUES (%s, 'Pendiente', %s, %s, %s, %s, %s)",
                    (fecha, comentario, motivo, cuit, id_promocion, id_usuario),
                )
                id_reporte = cursor.lastrowid
                cursor.execute(
                    "SELECT COUNT(*) AS cantidad FROM REPORTES_PROMOCION WHERE cuit = %s AND id_promocion = %s",
                    (cuit, id_promocion),
                )
                cantidad = cursor.fetchone()["cantidad"]
                if cantidad == REPORTES_PARA_AVISAR:
                    cursor.execute(
                        "SELECT id_tipo FROM TIPOS_NOTIFICACION "
                        "WHERE nombre = 'Promociones reportadas' AND destinatario = 'Administrador'"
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
                                (titulo, aviso, fecha, admin["id_usuario"], tipo["id_tipo"], f"promocion:{cuit}:{id_promocion}"),
                            )
            conexion.commit()
            return "nuevo", {"id_reporte": id_reporte, "estado": "Pendiente"}, cantidad
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()