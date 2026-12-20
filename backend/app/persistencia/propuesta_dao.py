from app.persistencia.conexion import obtener_conexion


class PropuestaDao:

    def registrar(self, id_itinerario, fecha, secuencia, distancia, tiempo, nueva, cierre, avisos):
        conexion = obtener_conexion()
        notificados = 0
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT fecha FROM DIA_ITINERARIO WHERE id_itinerario = %s AND fecha = %s FOR UPDATE",
                    (id_itinerario, fecha),
                )
                cursor.execute(
                    "SELECT 1 FROM DIA_ACT da JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
                    "WHERE da.id_itinerario = %s AND da.fecha = %s AND a.id_poi = %s "
                    "AND (da.estado IS NULL OR da.estado <> 'Rechazada')",
                    (id_itinerario, fecha, nueva[1]),
                )
                if cursor.fetchone() is not None:
                    conexion.rollback()
                    return None
                cursor.execute("INSERT INTO ACTIVIDADES (descripcion, id_poi) VALUES (%s, %s)", nueva)
                id_nueva = cursor.lastrowid
                for id_actividad, orden, inicio, fin in secuencia:
                    if id_actividad is None:
                        cursor.execute(
                            "INSERT INTO DIA_ACT (id_itinerario, fecha, id_actividad, orden_secuencia, hora_inicio_prevista, "
                            "hora_fin_prevista, estado, fecha_cierre_votacion) VALUES (%s, %s, %s, %s, %s, %s, 'En votación', %s)",
                            (id_itinerario, fecha, id_nueva, orden, inicio, fin, cierre),
                        )
                        continue
                    cursor.execute(
                        "UPDATE DIA_ACT SET orden_secuencia = %s WHERE id_itinerario = %s AND fecha = %s AND id_actividad = %s",
                        (orden, id_itinerario, fecha, id_actividad),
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
                        notificados += 1
            conexion.commit()
            return notificados
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()