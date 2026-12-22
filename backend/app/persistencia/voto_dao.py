from app.persistencia.conexion import obtener_conexion

RECUENTO = (
    "(SELECT COUNT(*) FROM VOTO_ACTIVIDAD v WHERE v.id_actividad = da.id_actividad AND v.valor_voto = 'A favor') AS a_favor, "
    "(SELECT COUNT(*) FROM VOTO_ACTIVIDAD v WHERE v.id_actividad = da.id_actividad AND v.valor_voto = 'En contra') AS en_contra "
)

ACTIVIDAD = (
    "SELECT da.id_itinerario, da.fecha, da.id_actividad, da.hora_inicio_prevista, da.estado, da.fecha_cierre_votacion, "
    "a.descripcion, p.nombre, di.dia, " + RECUENTO +
    "FROM DIA_ACT da JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
    "JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
    "JOIN DIA_ITINERARIO di ON di.id_itinerario = da.id_itinerario AND di.fecha = da.fecha "
)


class VotoDao:

    def get_abiertas(self, id_itinerario, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    ACTIVIDAD + "WHERE da.id_itinerario = %s AND da.estado = 'En votación' "
                    "AND da.fecha_cierre_votacion > %s ORDER BY da.fecha, da.hora_inicio_prevista",
                    (id_itinerario, ahora),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def get_actividad(self, id_itinerario, id_actividad):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(ACTIVIDAD + "WHERE da.id_itinerario = %s AND da.id_actividad = %s",
                               (id_itinerario, id_actividad))
                return cursor.fetchone()
        finally:
            conexion.close()

    def get_votos(self, id_actividad):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT v.id_usuario, u.nombre_completo, v.valor_voto, v.comentario, v.fecha_voto "
                    "FROM VOTO_ACTIVIDAD v JOIN USUARIOS u ON u.id_usuario = v.id_usuario "
                    "WHERE v.id_actividad = %s ORDER BY v.fecha_voto",
                    (id_actividad,),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def registrar(self, id_itinerario, id_actividad, id_usuario, valor, comentario, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT estado, fecha_cierre_votacion FROM DIA_ACT "
                    "WHERE id_itinerario = %s AND id_actividad = %s FOR UPDATE",
                    (id_itinerario, id_actividad),
                )
                actividad = cursor.fetchone()
                if actividad is None or actividad["estado"] != "En votación" or actividad["fecha_cierre_votacion"] <= ahora:
                    conexion.rollback()
                    return "cerrada"
                cursor.execute(
                    "SELECT id_voto FROM VOTO_ACTIVIDAD WHERE id_actividad = %s AND id_usuario = %s FOR UPDATE",
                    (id_actividad, id_usuario),
                )
                anterior = cursor.fetchone()
                if anterior is not None:
                    cursor.execute(
                        "UPDATE VOTO_ACTIVIDAD SET valor_voto = %s, comentario = %s, fecha_voto = %s "
                        "WHERE id_actividad = %s AND id_voto = %s",
                        (valor, comentario, ahora, id_actividad, anterior["id_voto"]),
                    )
                    resultado = "reemplazado"
                else:
                    cursor.execute(
                        "SELECT COALESCE(MAX(id_voto), 0) + 1 AS siguiente FROM VOTO_ACTIVIDAD WHERE id_actividad = %s",
                        (id_actividad,),
                    )
                    cursor.execute(
                        "INSERT INTO VOTO_ACTIVIDAD (id_actividad, id_voto, valor_voto, comentario, fecha_voto, id_usuario) "
                        "VALUES (%s, %s, %s, %s, %s, %s)",
                        (id_actividad, cursor.fetchone()["siguiente"], valor, comentario, ahora, id_usuario),
                    )
                    resultado = "registrado"
            conexion.commit()
            return resultado
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def get_vencidas(self, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    ACTIVIDAD.replace("FROM DIA_ACT da", ", i.id_usuario_creador, "
                                      "(SELECT v.valor_voto FROM VOTO_ACTIVIDAD v WHERE v.id_actividad = da.id_actividad "
                                      "AND v.id_usuario = i.id_usuario_creador) AS voto_creador "
                                      "FROM DIA_ACT da JOIN ITINERARIOS i ON i.id_itinerario = da.id_itinerario", 1)
                    + "WHERE da.estado = 'En votación' AND da.fecha_cierre_votacion <= %s AND i.estado <> 'Cancelado'",
                    (ahora,),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def cerrar(self, id_itinerario, fecha, id_actividad, estado, secuencia, distancia, tiempo, avisos):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT fecha FROM DIA_ITINERARIO WHERE id_itinerario = %s AND fecha = %s FOR UPDATE",
                    (id_itinerario, fecha),
                )
                cursor.execute(
                    "UPDATE DIA_ACT SET estado = %s WHERE id_itinerario = %s AND fecha = %s AND id_actividad = %s "
                    "AND estado = 'En votación'",
                    (estado, id_itinerario, fecha, id_actividad),
                )
                if cursor.rowcount == 0:
                    conexion.rollback()
                    return False
                if secuencia is not None:
                    for id_otra, orden in secuencia:
                        cursor.execute(
                            "UPDATE DIA_ACT SET orden_secuencia = %s WHERE id_itinerario = %s AND fecha = %s AND id_actividad = %s",
                            (orden, id_itinerario, fecha, id_otra),
                        )
                    cursor.execute(
                        "UPDATE DIA_ITINERARIO SET distancia_total_recorrida = %s, tiempo_total_traslado = %s "
                        "WHERE id_itinerario = %s AND fecha = %s",
                        (distancia, tiempo, id_itinerario, fecha),
                    )
                for id_usuario, titulo, mensaje, fecha_hora in avisos:
                    cursor.execute(
                        "SELECT t.id_tipo FROM TIPOS_NOTIFICACION t "
                        "LEFT JOIN CONFIG_NOTIF c ON c.id_tipo = t.id_tipo AND c.id_usuario = %s "
                        "WHERE t.nombre = 'Votaciones del grupo' AND t.destinatario = 'Viajero' "
                        "AND COALESCE(c.activa, TRUE) = TRUE",
                        (id_usuario,),
                    )
                    tipo = cursor.fetchone()
                    if tipo is not None:
                        cursor.execute(
                            "INSERT INTO NOTIFICACIONES (titulo, mensaje, fecha_hora, leida, id_usuario, id_tipo, destino) "
                            "VALUES (%s, %s, %s, FALSE, %s, %s, %s)",
                            (titulo, mensaje, fecha_hora, id_usuario, tipo["id_tipo"], f"itinerario:{id_itinerario}"),
                        )
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()