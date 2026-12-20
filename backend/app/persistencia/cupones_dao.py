from app.persistencia.canje_dao import PROMO_VIGENTE, SUSCRIPCION_ACTIVA
from app.persistencia.conexion import obtener_conexion

MIS_ITINERARIOS = (
    "(i.id_usuario_creador = %s OR EXISTS (SELECT 1 FROM GRUPO_VIAJE g JOIN GRUPOS_USUARIO gu ON gu.id_grupo = g.id_grupo "
    "WHERE g.id_itinerario = i.id_itinerario AND gu.id_usuario = %s))"
)


class CuponesDao:

    def disponibles(self, id_usuario, hoy):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT pr.cuit, pr.id_promocion, pr.titulo_promo, pr.tipo_beneficio, pr.porcentaje_descuento, "
                    "pr.monto_descuento, pr.fecha_fin, p.nombre AS nombre_local, c.nombre_ciudad, "
                    "da.fecha, di.dia, da.hora_inicio_prevista "
                    "FROM DIA_ACT da "
                    "JOIN DIA_ITINERARIO di ON di.id_itinerario = da.id_itinerario AND di.fecha = da.fecha "
                    "JOIN ITINERARIOS i ON i.id_itinerario = da.id_itinerario "
                    "JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
                    "JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
                    "JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
                    "JOIN COMERCIOS_ALIADOS ca ON ca.id_poi = a.id_poi AND ca.estado_solicitud = 'Aprobada' "
                    "JOIN PROMOCIONES pr ON pr.cuit = ca.cuit "
                    f"WHERE i.estado = 'Confirmado' AND da.fecha >= %s AND {MIS_ITINERARIOS} "
                    "AND (da.estado IS NULL OR da.estado <> 'Rechazada') "
                    f"AND {PROMO_VIGENTE} AND {SUSCRIPCION_ACTIVA} "
                    "ORDER BY da.fecha, da.hora_inicio_prevista",
                    (hoy, id_usuario, id_usuario, hoy, hoy, hoy),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def pendientes(self, id_usuario, desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT cuit, id_promocion, codigo_temporal, fecha FROM CANJES "
                    "WHERE id_usuario = %s AND estado_canje = 'Pendiente' AND fecha > %s",
                    (id_usuario, desde),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def usados(self, id_usuario, limite, salteo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) AS total FROM CANJES WHERE id_usuario = %s AND estado_canje = 'Utilizado'",
                    (id_usuario,),
                )
                total = cursor.fetchone()["total"]
                cursor.execute(
                    "SELECT c.codigo_temporal, c.fecha, pr.titulo_promo, pr.tipo_beneficio, pr.porcentaje_descuento, "
                    "pr.monto_descuento, p.nombre AS nombre_local FROM CANJES c "
                    "JOIN PROMOCIONES pr ON pr.cuit = c.cuit AND pr.id_promocion = c.id_promocion "
                    "JOIN COMERCIOS_ALIADOS ca ON ca.cuit = c.cuit JOIN PUNTO_DE_INTERES p ON p.id_poi = ca.id_poi "
                    "WHERE c.id_usuario = %s AND c.estado_canje = 'Utilizado' "
                    "ORDER BY c.fecha DESC, c.id_canje DESC LIMIT %s OFFSET %s",
                    (id_usuario, limite, salteo),
                )
                return total, cursor.fetchall()
        finally:
            conexion.close()