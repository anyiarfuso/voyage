import pymysql

from app.persistencia.conexion import obtener_conexion

TABLA_INEXISTENTE = 1146

MINUTOS_ENTRE_ACTUALIZACIONES = 2


class SesionesAbiertasDao:

    def validar(self, id_usuario, inicio, clave, vence, descripcion, ip, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT estado_usuario, sesiones_desde FROM USUARIOS WHERE id_usuario = %s", (id_usuario,))
                usuario = cursor.fetchone()
                if usuario is None or usuario["estado_usuario"] != "Activo":
                    return False
                if usuario["sesiones_desde"] is not None and inicio < usuario["sesiones_desde"]:
                    return False
                if clave is None:
                    return True
                try:
                    cursor.execute("SELECT id_sesion, id_usuario, cerrada, ultimo_uso FROM SESIONES_ABIERTAS WHERE clave = %s", (clave,))
                except pymysql.err.ProgrammingError as e:
                    if e.args[0] == TABLA_INEXISTENTE:
                        return True
                    raise
                sesion = cursor.fetchone()
                if sesion is not None:
                    if sesion["cerrada"] is not None or sesion["id_usuario"] != id_usuario:
                        return False
                    if (ahora - sesion["ultimo_uso"]).total_seconds() >= MINUTOS_ENTRE_ACTUALIZACIONES * 60:
                        cursor.execute("UPDATE SESIONES_ABIERTAS SET ultimo_uso = %s, ip = %s WHERE id_sesion = %s",
                                       (ahora, ip, sesion["id_sesion"]))
                        conexion.commit()
                    return True
                cursor.execute("SELECT MAX(cerrada) AS corte FROM SESIONES_ABIERTAS WHERE id_usuario = %s", (id_usuario,))
                corte = cursor.fetchone()["corte"]
                if corte is not None and inicio <= corte:
                    return False
                cursor.execute(
                    "INSERT IGNORE INTO SESIONES_ABIERTAS (id_usuario, clave, descripcion, ip, inicio, ultimo_uso, vence) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (id_usuario, clave, descripcion, ip, inicio, ahora, vence),
                )
                conexion.commit()
                return True
        finally:
            conexion.close()

    def listar(self, id_usuario, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT s.id_sesion, s.clave, s.descripcion, s.ip, s.inicio, s.ultimo_uso FROM SESIONES_ABIERTAS s "
                    "JOIN USUARIOS u ON u.id_usuario = s.id_usuario "
                    "WHERE s.id_usuario = %s AND s.cerrada IS NULL AND s.vence > %s "
                    "AND (u.sesiones_desde IS NULL OR s.inicio >= u.sesiones_desde) ORDER BY s.ultimo_uso DESC",
                    (id_usuario, ahora),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def cerrar(self, id_usuario, id_sesion, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE SESIONES_ABIERTAS SET cerrada = %s WHERE id_sesion = %s AND id_usuario = %s AND cerrada IS NULL",
                    (ahora, id_sesion, id_usuario),
                )
                cerradas = cursor.rowcount
            conexion.commit()
            return cerradas
        finally:
            conexion.close()

    def cerrar_por_clave(self, clave, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("UPDATE SESIONES_ABIERTAS SET cerrada = %s WHERE clave = %s AND cerrada IS NULL", (ahora, clave))
            conexion.commit()
        finally:
            conexion.close()

    def cerrar_otras(self, id_usuario, clave_actual, clave_corte, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE SESIONES_ABIERTAS SET cerrada = %s WHERE id_usuario = %s AND clave <> %s AND cerrada IS NULL",
                    (ahora, id_usuario, clave_actual),
                )
                cerradas = cursor.rowcount
                cursor.execute(
                    "INSERT INTO SESIONES_ABIERTAS (id_usuario, clave, descripcion, ip, inicio, ultimo_uso, vence, cerrada) "
                    "VALUES (%s, %s, 'Cierre de las demás sesiones', NULL, %s, %s, %s, %s)",
                    (id_usuario, clave_corte, ahora, ahora, ahora, ahora),
                )
            conexion.commit()
            return cerradas
        finally:
            conexion.close()