import pymysql

from app.persistencia.conexion import obtener_conexion

TABLA_INEXISTENTE = 1146
COLUMNAS = ("SELECT m.id_aviso, m.mensaje, m.hasta, m.creado, m.quitado, c.nombre_completo AS creado_por, "
            "q.nombre_completo AS quitado_por FROM AVISOS_MANTENIMIENTO m "
            "JOIN USUARIOS c ON c.id_usuario = m.id_admin "
            "LEFT JOIN USUARIOS q ON q.id_usuario = m.id_admin_quita ")


class MantenimientoDao:

    def vigente(self, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                try:
                    cursor.execute(COLUMNAS + "WHERE m.quitado IS NULL AND m.hasta > %s ORDER BY m.id_aviso DESC LIMIT 1", (ahora,))
                except pymysql.err.ProgrammingError as e:
                    if e.args[0] == TABLA_INEXISTENTE:
                        return None
                    raise
                return cursor.fetchone()
        finally:
            conexion.close()

    def historial(self, cantidad):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(COLUMNAS + "ORDER BY m.id_aviso DESC LIMIT %s", (cantidad,))
                return cursor.fetchall()
        finally:
            conexion.close()

    def publicar(self, mensaje, hasta, id_admin, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT GET_LOCK('voyage_mantenimiento', 5) AS ok")
                if not cursor.fetchone()["ok"]:
                    return None
                try:
                    cursor.execute("SELECT 1 FROM AVISOS_MANTENIMIENTO WHERE quitado IS NULL AND hasta > %s LIMIT 1", (ahora,))
                    if cursor.fetchone():
                        return None
                    cursor.execute(
                        "INSERT INTO AVISOS_MANTENIMIENTO (mensaje, hasta, id_admin, creado) VALUES (%s, %s, %s, %s)",
                        (mensaje, hasta, id_admin, ahora),
                    )
                    conexion.commit()
                    return cursor.lastrowid
                finally:
                    cursor.execute("SELECT RELEASE_LOCK('voyage_mantenimiento')")
        finally:
            conexion.close()

    def quitar(self, id_aviso, id_admin, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE AVISOS_MANTENIMIENTO SET quitado = %s, id_admin_quita = %s "
                    "WHERE id_aviso = %s AND quitado IS NULL AND hasta > %s",
                    (ahora, id_admin, id_aviso, ahora),
                )
                cambiados = cursor.rowcount
            conexion.commit()
            return cambiados
        finally:
            conexion.close()