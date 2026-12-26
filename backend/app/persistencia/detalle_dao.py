from app.persistencia.conexion import obtener_conexion


class DetalleDao:

    def _consultar(self, consulta, parametros):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(consulta, parametros)
                return cursor.fetchall()
        finally:
            conexion.close()

    def pagos(self, desde, hasta):
        return self._consultar(
            "SELECT ps.fecha_pago AS fecha, 'Suscripción de viajero' AS tipo, p.nombre AS concepto, ps.precio AS importe, "
            "ps.estado_pago AS estado FROM PAGO_SUSCRIPCION ps "
            "JOIN SUSCRIPCIONES s ON s.id_suscripcion = ps.id_suscripcion JOIN PLANES p ON p.id_plan = s.id_plan "
            "WHERE ps.fecha_pago >= %s AND ps.fecha_pago < %s "
            "UNION ALL SELECT pc.fecha_pago, 'Plan comercial', p.nombre, pc.importe, pc.estado_pago FROM PAGO_COMERCIO pc "
            "JOIN SUSCRIPCION_COMERCIO sc ON sc.id_suscripcion_comercio = pc.id_suscripcion_comercio "
            "JOIN PLANES p ON p.id_plan = sc.id_plan WHERE pc.fecha_pago >= %s AND pc.fecha_pago < %s "
            "UNION ALL SELECT pp.fecha_pago, 'Publicidad', 'Campaña publicitaria', pp.importe, pp.estado_pago "
            "FROM PAGO_PUBLICIDAD pp WHERE pp.fecha_pago >= %s AND pp.fecha_pago < %s "
            "ORDER BY fecha",
            (desde, hasta, desde, hasta, desde, hasta),
        )

    def canjes(self, desde, hasta, cuit=None):
        return self._consultar(
            "SELECT k.fecha, k.estado_canje AS estado, ca.razon_social AS comercio, p.titulo_promo AS promocion, "
            "k.id_usuario FROM CANJES k JOIN COMERCIOS_ALIADOS ca ON ca.cuit = k.cuit "
            "JOIN PROMOCIONES p ON p.cuit = k.cuit AND p.id_promocion = k.id_promocion "
            "WHERE k.fecha >= %s AND k.fecha < %s AND (%s IS NULL OR k.cuit = %s) ORDER BY k.fecha",
            (desde, hasta, cuit, cuit),
        )

    def visitas(self, id_ciudad, desde):
        return self._consultar(
            "SELECT da.fecha, p.nombre AS lugar, p.latitud, p.longitud, da.id_itinerario, "
            "COALESCE(da.estado, 'Planificada') AS estado FROM DIA_ACT da "
            "JOIN ITINERARIOS i ON i.id_itinerario = da.id_itinerario JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
            "JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
            "WHERE p.id_ciudad = %s AND i.estado <> 'Cancelado' AND (da.estado IS NULL OR da.estado <> 'Rechazada') "
            "AND (%s IS NULL OR da.fecha >= %s) ORDER BY da.fecha, p.nombre",
            (id_ciudad, desde, desde),
        )