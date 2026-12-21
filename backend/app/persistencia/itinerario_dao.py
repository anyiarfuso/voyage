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

    
    def get_itinerario_de_grupo(self, id_grupo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT i.id_itinerario, i.fecha_inicio, i.fecha_fin, i.estado, i.id_ciudad, i.id_usuario_creador, "
                    "(SELECT COUNT(*) FROM DIA_ITINERARIO d WHERE d.id_itinerario = i.id_itinerario) AS cant_dias "
                    "FROM GRUPO_VIAJE g JOIN ITINERARIOS i ON i.id_itinerario = g.id_itinerario "
                    "WHERE g.id_grupo = %s",
                    (id_grupo,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def guardar_en_grupo(self, itinerario, id_itinerario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT estado FROM ITINERARIOS WHERE id_itinerario = %s FOR UPDATE",
                    (id_itinerario,),
                )
                actual = cursor.fetchone()
                cursor.execute("SELECT 1 FROM DIA_ITINERARIO WHERE id_itinerario = %s LIMIT 1", (id_itinerario,))
                if actual is None or actual["estado"] != "Pendiente" or cursor.fetchone() is not None:
                    conexion.rollback()
                    return False
                cursor.execute(
                    "UPDATE ITINERARIOS SET presupuesto_maximo = %s, estado = %s WHERE id_itinerario = %s",
                    (itinerario.presupuesto_maximo, itinerario.estado, id_itinerario),
                )
                itinerario.id_itinerario = id_itinerario
                for dia in itinerario.dias:
                    cursor.execute(
                        "INSERT INTO DIA_ITINERARIO (id_itinerario, fecha, distancia_total_recorrida, tiempo_total_traslado, dia) "
                        "VALUES (%s, %s, %s, %s, %s)",
                        (id_itinerario, dia.fecha, dia.distancia_total_recorrida, dia.tiempo_total_traslado, dia.dia),
                    )
                    for dia_act in dia.actividades:
                        actividad = dia_act.actividad
                        cursor.execute(
                            "INSERT INTO ACTIVIDADES (descripcion, id_poi) VALUES (%s, %s)",
                            (actividad.descripcion, actividad.poi.id_poi),
                        )
                        actividad.id_actividad = cursor.lastrowid
                        cursor.execute(
                            "INSERT INTO DIA_ACT (id_itinerario, fecha, id_actividad, orden_secuencia, "
                            "hora_inicio_prevista, hora_fin_prevista) VALUES (%s, %s, %s, %s, %s, %s)",
                            (id_itinerario, dia.fecha, actividad.id_actividad, dia_act.orden_secuencia,
                             dia_act.hora_inicio_prevista, dia_act.hora_fin_prevista),
                        )
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def get_itinerario(self, id_itinerario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT i.id_itinerario, i.fecha_inicio, i.fecha_fin, i.presupuesto_maximo, i.estado, "
                                        "i.id_usuario_creador, i.id_ciudad, c.nombre_ciudad, g.id_grupo, g.nombre_grupo "
                    "FROM ITINERARIOS i JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
                    "LEFT JOIN GRUPO_VIAJE g ON g.id_itinerario = i.id_itinerario "
                    "WHERE i.id_itinerario = %s",
                    (id_itinerario,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def get_integrantes(self, id_grupo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT id_usuario FROM GRUPOS_USUARIO WHERE id_grupo = %s", (id_grupo,))
                return [f["id_usuario"] for f in cursor.fetchall()]
        finally:
            conexion.close()

    def get_dias(self, id_itinerario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT fecha, dia, distancia_total_recorrida, tiempo_total_traslado FROM DIA_ITINERARIO "
                    "WHERE id_itinerario = %s ORDER BY fecha",
                    (id_itinerario,),
                )
                dias = cursor.fetchall()
                cursor.execute(
                    "SELECT da.fecha, da.id_actividad, da.orden_secuencia, da.hora_inicio_prevista, "
                    "da.hora_fin_prevista, da.estado, a.descripcion, p.id_poi, p.nombre, p.latitud, p.longitud, "
                    "cat.nombre_categoria "
                    "FROM DIA_ACT da JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
                    "JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
                    "JOIN CATEGORIAS cat ON cat.id_categoria = p.id_categoria "
                    "WHERE da.id_itinerario = %s AND (da.estado IS NULL OR da.estado <> 'Rechazada') "
                    "ORDER BY da.fecha, da.orden_secuencia",
                    (id_itinerario,),
                )
                actividades = cursor.fetchall()
            for d in dias:
                d["actividades"] = [a for a in actividades if a["fecha"] == d["fecha"]]
            return dias
        finally:
            conexion.close()

    def get_horarios(self, id_poi):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT dia, hora_inicio, hora_fin FROM HORARIO_POI WHERE id_poi = %s", (id_poi,))
                return {f["dia"]: (f["hora_inicio"], f["hora_fin"]) for f in cursor.fetchall()}
        finally:
            conexion.close()

    def get_lugares(self, id_ciudad, fecha_excluida, id_itinerario, texto):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                filtro = "%" + texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
                cursor.execute(
                    "SELECT p.id_poi, p.nombre, p.direccion_fisica, p.tiempo_prom_estimado, cat.nombre_categoria "
                    "FROM PUNTO_DE_INTERES p JOIN CATEGORIAS cat ON cat.id_categoria = p.id_categoria "
                    "WHERE p.id_ciudad = %s AND p.nombre LIKE %s AND p.id_poi NOT IN ("
                    "  SELECT a.id_poi FROM DIA_ACT da JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
                    "  WHERE da.id_itinerario = %s AND da.fecha = %s) "
                    "ORDER BY p.popularidad_score DESC, p.nombre LIMIT 30",
                    (id_ciudad, filtro, id_itinerario, fecha_excluida),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def get_poi(self, id_poi):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_poi, nombre, descripcion, latitud, longitud, tiempo_prom_estimado, id_ciudad "
                    "FROM PUNTO_DE_INTERES WHERE id_poi = %s",
                    (id_poi,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def actualizar_dia(self, id_itinerario, fecha, secuencia, id_eliminada, distancia, tiempo, avisos, nueva=None):
        conexion = obtener_conexion()
        notificados = 0
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT fecha FROM DIA_ITINERARIO WHERE id_itinerario = %s AND fecha = %s FOR UPDATE",
                    (id_itinerario, fecha),
                )
                id_nueva = None
                if nueva is not None:
                    cursor.execute("INSERT INTO ACTIVIDADES (descripcion, id_poi) VALUES (%s, %s)", nueva)
                    id_nueva = cursor.lastrowid
                if id_eliminada is not None:
                    cursor.execute(
                        "DELETE FROM DIA_ACT WHERE id_itinerario = %s AND fecha = %s AND id_actividad = %s",
                        (id_itinerario, fecha, id_eliminada),
                    )
                for id_actividad, orden, inicio, fin in secuencia:
                    if id_actividad is None:
                        cursor.execute(
                            "INSERT INTO DIA_ACT (id_itinerario, fecha, id_actividad, orden_secuencia, "
                            "hora_inicio_prevista, hora_fin_prevista) VALUES (%s, %s, %s, %s, %s, %s)",
                            (id_itinerario, fecha, id_nueva, orden, inicio, fin),
                        )
                        continue
                    cursor.execute(
                        "UPDATE DIA_ACT SET orden_secuencia = %s, hora_inicio_prevista = %s, hora_fin_prevista = %s "
                        "WHERE id_itinerario = %s AND fecha = %s AND id_actividad = %s",
                        (orden, inicio, fin, id_itinerario, fecha, id_actividad),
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
                        "WHERE t.nombre = 'Cambios en el itinerario' AND t.destinatario = 'Viajero' "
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