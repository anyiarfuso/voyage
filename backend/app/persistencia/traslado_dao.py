from datetime import datetime, timedelta

from app.persistencia.conexion import obtener_conexion


class TrasladoDao:

    def get_traslados(self, ids_poi, max_dias=None):
        if not ids_poi:
            return {}
        marcas = ", ".join(["%s"] * len(ids_poi))
        sql = (
            "SELECT id_poi_origen, id_poi_destino, distancia, tiempo FROM TIEMPOS_TRASLADO "
            f"WHERE id_poi_origen IN ({marcas}) AND id_poi_destino IN ({marcas})"
        )
        parametros = list(ids_poi) * 2
        if max_dias is not None:
            sql += " AND fecha_consulta >= %s"
            parametros.append(datetime.now() - timedelta(days=max_dias))

        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(sql, parametros)
                return {(f["id_poi_origen"], f["id_poi_destino"]): (f["distancia"], f["tiempo"])
                        for f in cursor.fetchall()}
        finally:
            conexion.close()

    def guardar(self, traslados):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                for (origen, destino), (distancia, tiempo) in traslados.items():
                    cursor.execute(
                        "INSERT INTO TIEMPOS_TRASLADO "
                        "  (id_poi_origen, id_poi_destino, distancia, tiempo, fecha_consulta) "
                        "VALUES (%s, %s, %s, %s, NOW()) "
                        "ON DUPLICATE KEY UPDATE distancia = VALUES(distancia), "
                        "  tiempo = VALUES(tiempo), fecha_consulta = NOW()",
                        (origen, destino, distancia, tiempo),
                    )
            conexion.commit()
        finally:
            conexion.close()