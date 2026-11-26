from app.persistencia.conexion import obtener_conexion


class ItinerarioDao:

    def save(self, itinerario):
        """Guarda el itinerario con sus días y actividades en una sola transacción."""
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO ITINERARIOS
                           (fecha_inicio, fecha_fin, presupuesto_maximo, estado,
                            id_ciudad, id_usuario_creador)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (itinerario.fecha_inicio, itinerario.fecha_fin, itinerario.presupuesto_maximo,
                     itinerario.estado, itinerario.id_ciudad, itinerario.id_usuario_creador),
                )
                itinerario.id_itinerario = cursor.lastrowid  

                for dia in itinerario.dias:
                    cursor.execute(
                        """INSERT INTO DIA_ITINERARIO
                               (id_itinerario, fecha, distancia_total_recorrida,
                                tiempo_total_traslado, dia)
                           VALUES (%s, %s, %s, %s, %s)""",
                        (itinerario.id_itinerario, dia.fecha, dia.distancia_total_recorrida,
                         dia.tiempo_total_traslado, dia.dia),
                    )
                    for dia_act in dia.actividades:
                        actividad = dia_act.actividad
                        cursor.execute(
                            "INSERT INTO ACTIVIDADES (descripcion, id_poi) VALUES (%s, %s)",
                            (actividad.descripcion, actividad.poi.id_poi),
                        )
                        actividad.id_actividad = cursor.lastrowid
                        cursor.execute(
                            """INSERT INTO DIA_ACT
                                   (id_itinerario, fecha, id_actividad, orden_secuencia,
                                    hora_inicio_prevista, hora_fin_prevista)
                               VALUES (%s, %s, %s, %s, %s, %s)""",
                            (itinerario.id_itinerario, dia.fecha, actividad.id_actividad,
                             dia_act.orden_secuencia, dia_act.hora_inicio_prevista,
                             dia_act.hora_fin_prevista),
                        )
            conexion.commit() 
            return True
        except Exception:
            conexion.rollback()  
            raise
        finally:
            conexion.close()