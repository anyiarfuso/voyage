from app.dominio.punto_de_interes import Punto_De_Interes
from app.persistencia.conexion import obtener_conexion


class PoiDao:

    def get_pois_por_preferencias(self, id_ciudad, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT p.id_poi, p.nombre, p.descripcion, p.latitud, p.longitud, "
                    "       p.popularidad_score, p.tiempo_prom_estimado, c.nombre_categoria "
                    "FROM PUNTO_DE_INTERES p "
                    "JOIN CATEGORIAS c ON c.id_categoria = p.id_categoria "
                    "JOIN PREFERENCIAS_USUARIO pu ON pu.id_categoria = p.id_categoria "
                    "WHERE p.id_ciudad = %s "
                    "  AND pu.id_usuario = %s "
                    "  AND pu.tipo_preferencia = 'Categoría de interés' "
                    "  AND pu.valor IS NOT NULL "
                    "ORDER BY p.popularidad_score DESC, p.descripcion IS NULL ",
                    (id_ciudad, id_usuario),
                )
                pois = []
                for f in cursor.fetchall():
                    pois.append(Punto_De_Interes(
                        f["id_poi"], f["nombre"], f["descripcion"],
                        float(f["latitud"]), float(f["longitud"]),
                        f["popularidad_score"], f["tiempo_prom_estimado"], f["nombre_categoria"],
                    ))
                return pois
        finally:
            conexion.close()

    def guardar_pois(self, id_ciudad, lugares):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT id_categoria, nombre_categoria FROM CATEGORIAS")
                categorias = {f["nombre_categoria"]: f["id_categoria"] for f in cursor.fetchall()}

                for l in lugares:
                    cursor.execute(
                        """INSERT INTO PUNTO_DE_INTERES
                               (nombre, descripcion, direccion_fisica, latitud, longitud,
                                popularidad_score, id_externo, id_ciudad, id_categoria)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                           ON DUPLICATE KEY UPDATE
                               nombre = VALUES(nombre),
                               descripcion = VALUES(descripcion),
                               direccion_fisica = VALUES(direccion_fisica),
                               latitud = VALUES(latitud),
                               longitud = VALUES(longitud),
                               popularidad_score = VALUES(popularidad_score),
                               id_categoria = VALUES(id_categoria)""",
                        (l["nombre"], l.get("descripcion"), l.get("direccion"),
                         l["latitud"], l["longitud"], l.get("popularidad", 0),
                         l["id_externo"], id_ciudad, categorias[l["categoria"]]),
                    )
            conexion.commit()
        finally:
            conexion.close()