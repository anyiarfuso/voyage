from app.persistencia.conexion import obtener_conexion
from app.persistencia.notificador import notificar


class CalidadDao:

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

    def datos(self, hoy, limite_verificacion):
        def trabajo(cursor):
            datos = {}
            cursor.execute(
                "SELECT p.id_poi, p.nombre, p.latitud, p.longitud, c.id_ciudad, c.nombre_ciudad, "
                "c.latitud_centro, c.longitud_centro FROM PUNTO_DE_INTERES p JOIN CIUDADES c ON c.id_ciudad = p.id_ciudad"
            )
            datos["lugares"] = cursor.fetchall()
            cursor.execute(
                "SELECT u.nombre_completo, s.fecha_vencimiento FROM SUSCRIPCIONES s JOIN USUARIOS u ON u.id_usuario = s.id_usuario "
                "WHERE s.estado_suscripcion = 'Activa' AND s.fecha_vencimiento < %s ORDER BY s.fecha_vencimiento",
                (hoy,),
            )
            datos["suscripciones_vencidas"] = cursor.fetchall()
            cursor.execute("SELECT COUNT(*) AS n FROM SUSCRIPCIONES WHERE estado_suscripcion = 'Activa'")
            datos["suscripciones_activas"] = cursor.fetchone()["n"]
            cursor.execute(
                "SELECT p.titulo_promo, ca.razon_social, p.fecha_fin FROM PROMOCIONES p JOIN COMERCIOS_ALIADOS ca ON ca.cuit = p.cuit "
                "WHERE p.estado = 'Activa' AND p.fecha_fin < %s ORDER BY p.fecha_fin",
                (hoy,),
            )
            datos["promociones_vencidas"] = cursor.fetchall()
            cursor.execute("SELECT COUNT(*) AS n FROM PROMOCIONES WHERE estado = 'Activa'")
            datos["promociones_activas"] = cursor.fetchone()["n"]
            cursor.execute(
                "SELECT ca.razon_social FROM COMERCIOS_ALIADOS ca "
                "WHERE ca.estado_solicitud = 'Aprobada' AND NOT EXISTS (SELECT 1 FROM HORARIO_POI h WHERE h.id_poi = ca.id_poi) "
                "ORDER BY ca.razon_social"
            )
            datos["comercios_sin_horario"] = [f["razon_social"] for f in cursor.fetchall()]
            cursor.execute("SELECT COUNT(*) AS n FROM COMERCIOS_ALIADOS WHERE estado_solicitud = 'Aprobada'")
            datos["comercios"] = cursor.fetchone()["n"]
            cursor.execute(
                "SELECT d.fecha, d.dia, c.nombre_ciudad FROM DIA_ITINERARIO d "
                "JOIN ITINERARIOS i ON i.id_itinerario = d.id_itinerario JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
                "WHERE i.estado <> 'Cancelado' AND d.fecha >= %s AND NOT EXISTS ("
                " SELECT 1 FROM DIA_ACT a WHERE a.id_itinerario = d.id_itinerario AND a.fecha = d.fecha "
                " AND (a.estado IS NULL OR a.estado <> 'Rechazada')) ORDER BY d.fecha",
                (hoy,),
            )
            datos["dias_vacios"] = cursor.fetchall()
            cursor.execute(
                "SELECT COUNT(*) AS n FROM DIA_ITINERARIO d JOIN ITINERARIOS i ON i.id_itinerario = d.id_itinerario "
                "WHERE i.estado <> 'Cancelado' AND d.fecha >= %s",
                (hoy,),
            )
            datos["dias_futuros"] = cursor.fetchone()["n"]
            cursor.execute(
                "SELECT nombre_completo, vencimiento_token FROM USUARIOS "
                "WHERE estado_usuario = 'Pendiente de verificación' AND (vencimiento_token IS NULL OR vencimiento_token < %s) "
                "ORDER BY vencimiento_token",
                (limite_verificacion,),
            )
            datos["sin_verificar"] = cursor.fetchall()
            cursor.execute("SELECT COUNT(*) AS n FROM USUARIOS WHERE estado_usuario <> 'Eliminado'")
            datos["usuarios"] = cursor.fetchone()["n"]
            return datos
        return self._consultar(trabajo)

    def avisar_admins(self, titulo, mensaje, ahora, inicio_del_dia):
        def trabajo(cursor):
            cursor.execute("SELECT id_usuario FROM USUARIOS WHERE rol = 'Administrador' AND estado_usuario = 'Activo'")
            return sum(
                1 for admin in cursor.fetchall()
                if notificar(cursor, admin["id_usuario"], "Calidad de datos", "Administrador", titulo, mensaje, ahora,
                             "admin:calidad", sin_repetir_desde=inicio_del_dia)
            )
        return self._consultar(trabajo, guardar=True)