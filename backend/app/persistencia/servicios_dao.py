from app.persistencia.conexion import obtener_conexion
from app.persistencia.notificador import notificar


class ServiciosDao:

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

    def resumen(self, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT servicio, COUNT(*) AS llamadas, SUM(NOT exitosa) AS fallas, AVG(duracion_ms) AS promedio "
                "FROM LLAMADAS_SERVICIOS WHERE fecha_hora >= %s GROUP BY servicio",
                (desde,),
            )
            return {f["servicio"]: f for f in cursor.fetchall()}
        return self._consultar(trabajo)

    def duraciones(self, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT servicio, duracion_ms FROM LLAMADAS_SERVICIOS WHERE fecha_hora >= %s AND exitosa ORDER BY servicio, duracion_ms",
                (desde,),
            )
            resultado = {}
            for f in cursor.fetchall():
                resultado.setdefault(f["servicio"], []).append(f["duracion_ms"])
            return resultado
        return self._consultar(trabajo)

    def por_dia(self, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT servicio, DATE(fecha_hora) AS dia, COUNT(*) AS llamadas, SUM(NOT exitosa) AS fallas "
                "FROM LLAMADAS_SERVICIOS WHERE fecha_hora >= %s GROUP BY servicio, DATE(fecha_hora)",
                (desde,),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def ultimas(self, cantidad):
        def trabajo(cursor):
            cursor.execute(
                "SELECT servicio, fecha_hora, exitosa, detalle FROM ("
                " SELECT servicio, fecha_hora, exitosa, detalle, "
                " ROW_NUMBER() OVER (PARTITION BY servicio ORDER BY fecha_hora DESC, id_llamada DESC) AS orden "
                " FROM LLAMADAS_SERVICIOS) x WHERE orden <= %s ORDER BY servicio, orden",
                (cantidad,),
            )
            resultado = {}
            for f in cursor.fetchall():
                resultado.setdefault(f["servicio"], []).append(f)
            return resultado
        return self._consultar(trabajo)

    def ultima_falla(self):
        def trabajo(cursor):
            cursor.execute(
                "SELECT servicio, MAX(fecha_hora) AS fecha_hora FROM LLAMADAS_SERVICIOS WHERE NOT exitosa GROUP BY servicio"
            )
            fechas = cursor.fetchall()
            resultado = {}
            for f in fechas:
                cursor.execute(
                    "SELECT detalle FROM LLAMADAS_SERVICIOS WHERE servicio = %s AND fecha_hora = %s AND NOT exitosa "
                    "ORDER BY id_llamada DESC LIMIT 1",
                    (f["servicio"], f["fecha_hora"]),
                )
                resultado[f["servicio"]] = {"fecha_hora": f["fecha_hora"], "detalle": cursor.fetchone()["detalle"]}
            return resultado
        return self._consultar(trabajo)

    def avisar_admins(self, servicio, titulo, mensaje, ahora):
        def trabajo(cursor):
            cursor.execute("SELECT id_usuario FROM USUARIOS WHERE rol = 'Administrador' AND estado_usuario = 'Activo'")
            destino = f"admin:servicios:{servicio}:{ahora.date().isoformat()}"[:60]
            return sum(
                1 for admin in cursor.fetchall()
                if notificar(cursor, admin["id_usuario"], "Servicios externos", "Administrador", titulo, mensaje, ahora,
                             destino, una_vez=True)
            )
        return self._consultar(trabajo, guardar=True)