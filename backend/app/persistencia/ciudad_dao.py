from app.dominio.ciudad import Ciudad
from app.persistencia.conexion import obtener_conexion


class CiudadDao:

    def get_one(self, id_ciudad):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_ciudad, nombre_ciudad, latitud_centro, longitud_centro, "
                    "       fecha_actualizacion_pois "
                    "FROM CIUDADES WHERE id_ciudad = %s",
                    (id_ciudad,),
                )
                f = cursor.fetchone()
                if f is None:
                    return None
                return Ciudad(f["id_ciudad"], f["nombre_ciudad"],
                              float(f["latitud_centro"]), float(f["longitud_centro"]),
                              f["fecha_actualizacion_pois"])
        finally:
            conexion.close()

    def marcar_pois_actualizados(self, id_ciudad):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE CIUDADES SET fecha_actualizacion_pois = NOW() WHERE id_ciudad = %s",
                    (id_ciudad,),
                )
            conexion.commit()
        finally:
            conexion.close()
    
    def get_or_create(self, nombre_ciudad, pais, latitud, longitud, timezone):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT id_ciudad FROM CIUDADES WHERE nombre_ciudad = %s AND pais = %s",
                               (nombre_ciudad, pais))
                fila = cursor.fetchone()
                if fila:
                    return fila["id_ciudad"]
                cursor.execute(
                    """INSERT INTO CIUDADES (nombre_ciudad, pais, latitud_centro, longitud_centro, timezone)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (nombre_ciudad, pais, latitud, longitud, timezone),
                )
                id_ciudad = cursor.lastrowid
            conexion.commit()
            return id_ciudad
        finally:
            conexion.close()