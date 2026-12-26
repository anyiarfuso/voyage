from app.persistencia.conexion import obtener_conexion
from app.persistencia.notificador import notificar


class SospechosasDao:

    def _consultar(self, trabajo, guardar=False):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                resultado = trabajo(cursor)
            if guardar:
                conexion.commit()
            return resultado
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def primeros_accesos(self, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT d.ip, d.id_usuario, d.primera_vez, u.mail FROM DISPOSITIVOS_CONOCIDOS d "
                "JOIN USUARIOS u ON u.id_usuario = d.id_usuario WHERE d.primera_vez >= %s AND d.ip IS NOT NULL",
                (desde,),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def canjes(self, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT k.id_usuario, u.mail, u.nombre_completo, k.fecha, k.cuit, c.razon_social, k.id_promocion, p.titulo_promo "
                "FROM CANJES k JOIN USUARIOS u ON u.id_usuario = k.id_usuario "
                "JOIN COMERCIOS_ALIADOS c ON c.cuit = k.cuit "
                "JOIN PROMOCIONES p ON p.cuit = k.cuit AND p.id_promocion = k.id_promocion "
                "WHERE k.fecha >= %s AND k.estado_canje IN ('Utilizado', 'Pendiente') ORDER BY k.id_usuario, k.fecha",
                (desde,),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def reportes(self, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT r.id_usuario, u.mail, u.nombre_completo, r.fecha, p.titulo_promo FROM REPORTES_PROMOCION r "
                "JOIN USUARIOS u ON u.id_usuario = r.id_usuario "
                "JOIN PROMOCIONES p ON p.cuit = r.cuit AND p.id_promocion = r.id_promocion "
                "WHERE r.fecha >= %s ORDER BY r.id_usuario, r.fecha",
                (desde,),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def avisar_admins(self, titulo, mensaje, ahora, inicio_del_dia):
        def trabajo(cursor):
            cursor.execute("SELECT id_usuario FROM USUARIOS WHERE rol = 'Administrador' AND estado_usuario = 'Activo'")
            return sum(
                1 for admin in cursor.fetchall()
                if notificar(cursor, admin["id_usuario"], "Actividad sospechosa", "Administrador", titulo, mensaje, ahora,
                             "admin:sospechosas", sin_repetir_desde=inicio_del_dia)
            )
        return self._consultar(trabajo, guardar=True)