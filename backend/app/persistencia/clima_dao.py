from app.persistencia.conexion import obtener_conexion


class ClimaDao:

    def get_ciudad(self, id_itinerario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT c.latitud_centro, c.longitud_centro, c.timezone FROM ITINERARIOS i "
                    "JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad WHERE i.id_itinerario = %s",
                    (id_itinerario,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()