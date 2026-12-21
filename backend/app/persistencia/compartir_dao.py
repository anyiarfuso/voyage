from app.persistencia.conexion import obtener_conexion


class CompartirDao:

    def asignar_enlace(self, id_itinerario, codigo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE ITINERARIOS SET enlace = %s WHERE id_itinerario = %s AND enlace IS NULL",
                    (codigo, id_itinerario),
                )
                cursor.execute("SELECT enlace FROM ITINERARIOS WHERE id_itinerario = %s", (id_itinerario,))
                enlace = cursor.fetchone()["enlace"]
            conexion.commit()
            return enlace
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def get_enlace(self, id_itinerario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT enlace FROM ITINERARIOS WHERE id_itinerario = %s", (id_itinerario,))
                fila = cursor.fetchone()
                return fila["enlace"] if fila else None
        finally:
            conexion.close()

    def get_por_enlace(self, codigo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT i.id_itinerario, i.fecha_inicio, i.fecha_fin, i.presupuesto_maximo, i.estado, "
                    "c.nombre_ciudad, g.nombre_grupo "
                    "FROM ITINERARIOS i JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
                    "LEFT JOIN GRUPO_VIAJE g ON g.id_itinerario = i.id_itinerario "
                    "WHERE i.enlace = %s",
                    (codigo,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def get_precios(self, id_itinerario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT da.id_actividad, p.precio_estimado FROM DIA_ACT da "
                    "JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
                    "JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi WHERE da.id_itinerario = %s",
                    (id_itinerario,),
                )
                return {f["id_actividad"]: f["precio_estimado"] for f in cursor.fetchall()}
        finally:
            conexion.close()