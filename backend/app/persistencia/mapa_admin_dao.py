from app.persistencia.conexion import obtener_conexion

FILTRO_ACTIVIDAD = (
    "i.estado <> 'Cancelado' AND (da.estado IS NULL OR da.estado <> 'Rechazada') AND (%s IS NULL OR da.fecha >= %s)"
)
FILTRO_CANJE = "k.estado_canje = 'Utilizado' AND (%s IS NULL OR k.fecha >= %s)"


class MapaAdminDao:

    def _consultar(self, trabajo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                return trabajo(cursor)
        finally:
            conexion.close()

    def ciudades(self, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT c.id_ciudad, c.nombre_ciudad, c.latitud_centro, c.longitud_centro, "
                "(SELECT COUNT(*) FROM DIA_ACT da JOIN ITINERARIOS i ON i.id_itinerario = da.id_itinerario "
                " JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
                f" WHERE p.id_ciudad = c.id_ciudad AND {FILTRO_ACTIVIDAD}) AS actividades, "
                "(SELECT COUNT(*) FROM CANJES k JOIN COMERCIOS_ALIADOS ca ON ca.cuit = k.cuit "
                " JOIN PUNTO_DE_INTERES p ON p.id_poi = ca.id_poi "
                f" WHERE p.id_ciudad = c.id_ciudad AND {FILTRO_CANJE}) AS canjes "
                "FROM CIUDADES c ORDER BY c.nombre_ciudad",
                (desde, desde, desde, desde),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def ciudad(self, id_ciudad):
        def trabajo(cursor):
            cursor.execute(
                "SELECT id_ciudad, nombre_ciudad, latitud_centro, longitud_centro FROM CIUDADES WHERE id_ciudad = %s",
                (id_ciudad,),
            )
            return cursor.fetchone()
        return self._consultar(trabajo)

    def actividades_por_lugar(self, id_ciudad, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT p.id_poi, p.nombre, p.latitud, p.longitud, COUNT(*) AS cantidad "
                "FROM DIA_ACT da JOIN ITINERARIOS i ON i.id_itinerario = da.id_itinerario "
                "JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
                f"WHERE p.id_ciudad = %s AND {FILTRO_ACTIVIDAD} "
                "GROUP BY p.id_poi, p.nombre, p.latitud, p.longitud",
                (id_ciudad, desde, desde),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def canjes_por_lugar(self, id_ciudad, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT p.id_poi, p.nombre, p.latitud, p.longitud, COUNT(*) AS cantidad "
                "FROM CANJES k JOIN COMERCIOS_ALIADOS ca ON ca.cuit = k.cuit JOIN PUNTO_DE_INTERES p ON p.id_poi = ca.id_poi "
                f"WHERE p.id_ciudad = %s AND {FILTRO_CANJE} "
                "GROUP BY p.id_poi, p.nombre, p.latitud, p.longitud",
                (id_ciudad, desde, desde),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def comercios(self, id_ciudad):
        def trabajo(cursor):
            cursor.execute(
                "SELECT ca.razon_social, p.id_poi, p.latitud, p.longitud FROM COMERCIOS_ALIADOS ca "
                "JOIN PUNTO_DE_INTERES p ON p.id_poi = ca.id_poi "
                "WHERE p.id_ciudad = %s AND ca.estado_solicitud = 'Aprobada' ORDER BY ca.razon_social",
                (id_ciudad,),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)