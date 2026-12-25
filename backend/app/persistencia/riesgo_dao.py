from app.persistencia.conexion import obtener_conexion

PARTICIPACIONES = (
    "SELECT i.id_usuario_creador AS id_usuario, i.fecha_inicio AS fecha FROM ITINERARIOS i "
    "LEFT JOIN GRUPO_VIAJE g ON g.id_itinerario = i.id_itinerario WHERE g.id_grupo IS NULL AND i.estado <> 'Cancelado' "
    "UNION ALL SELECT gu.id_usuario, i.fecha_inicio FROM GRUPO_VIAJE g "
    "JOIN GRUPOS_USUARIO gu ON gu.id_grupo = g.id_grupo JOIN ITINERARIOS i ON i.id_itinerario = g.id_itinerario "
    "WHERE i.estado <> 'Cancelado'"
)
EVENTOS = {
    "canjes": "SELECT id_usuario, DATE(fecha) AS fecha FROM CANJES",
    "votos": "SELECT id_usuario, DATE(fecha_voto) AS fecha FROM VOTO_ACTIVIDAD",
    "gastos": "SELECT id_usuario_pagador AS id_usuario, fecha FROM GASTOS WHERE estado = 'Activo'",
    "consultas": "SELECT id_usuario, DATE(fecha) AS fecha FROM CONSULTAS_SOPORTE",
    "viajes": PARTICIPACIONES,
}


class RiesgoDao:

    def _consultar(self, trabajo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                return trabajo(cursor)
        finally:
            conexion.close()

    def suscripciones(self):
        def trabajo(cursor):
            cursor.execute(
                "SELECT s.id_suscripcion, s.id_usuario, s.fecha_inicio, s.fecha_vencimiento, s.estado_suscripcion, "
                "u.nombre_completo, p.nombre AS plan FROM SUSCRIPCIONES s "
                "JOIN PLANES p ON p.id_plan = s.id_plan JOIN USUARIOS u ON u.id_usuario = s.id_usuario "
                "WHERE p.destinatario = 'Viajero' AND p.duracion >= 30 AND u.estado_usuario = 'Activo' "
                "ORDER BY s.id_usuario, s.fecha_inicio, s.id_suscripcion"
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def eventos(self):
        def trabajo(cursor):
            resultado = {}
            for tipo, consulta in EVENTOS.items():
                cursor.execute(f"SELECT x.id_usuario, x.fecha FROM ({consulta}) x JOIN USUARIOS u ON u.id_usuario = x.id_usuario "
                               "WHERE u.rol = 'Viajero'")
                for fila in cursor.fetchall():
                    resultado.setdefault(fila["id_usuario"], {}).setdefault(tipo, []).append(fila["fecha"])
            return resultado
        return self._consultar(trabajo)