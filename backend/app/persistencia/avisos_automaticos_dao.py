from app.persistencia.conexion import obtener_conexion
from app.persistencia.notificador import notificar

PARTICIPANTES = (
    "SELECT i.id_usuario_creador AS id_usuario FROM ITINERARIOS i WHERE i.id_itinerario = %s "
    "UNION SELECT gu.id_usuario FROM GRUPO_VIAJE g JOIN GRUPOS_USUARIO gu ON gu.id_grupo = g.id_grupo "
    "WHERE g.id_itinerario = %s"
)


class AvisosAutomaticosDao:

    def _ejecutar(self, trabajo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                resultado = trabajo(cursor)
            conexion.commit()
            return resultado
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def _avisar_participantes(self, cursor, id_itinerario, tipo, titulo, mensaje, ahora, prefijo="itinerario"):
        cursor.execute(PARTICIPANTES, (id_itinerario, id_itinerario))
        enviados = 0
        for fila in cursor.fetchall():
            if notificar(cursor, fila["id_usuario"], tipo, "Viajero", titulo, mensaje, ahora,
                         f"{prefijo}:{id_itinerario}", una_vez=True):
                enviados += 1
        return enviados

    def viajes_que_empiezan(self, desde, hasta):
        def trabajo(cursor):
            cursor.execute(
                "SELECT i.id_itinerario, i.fecha_inicio, i.fecha_fin, c.nombre_ciudad, "
                "c.latitud_centro, c.longitud_centro, c.timezone "
                "FROM ITINERARIOS i JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
                "WHERE i.estado = 'Confirmado' AND i.fecha_inicio BETWEEN %s AND %s",
                (desde, hasta),
            )
            return cursor.fetchall()
        return self._ejecutar(trabajo)

    def recordar_viajes(self, manana, ahora):
        def trabajo(cursor):
            cursor.execute(
                "SELECT i.id_itinerario, c.nombre_ciudad, "
                "(SELECT CONCAT(p.nombre, ' a las ', TIME_FORMAT(da.hora_inicio_prevista, '%%H:%%i')) "
                " FROM DIA_ACT da JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
                " JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
                " WHERE da.id_itinerario = i.id_itinerario AND da.fecha = i.fecha_inicio "
                " AND (da.estado IS NULL OR da.estado = 'Aprobada') "
                " ORDER BY da.hora_inicio_prevista LIMIT 1) AS primera "
                "FROM ITINERARIOS i JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
                "WHERE i.estado = 'Confirmado' AND i.fecha_inicio = %s",
                (manana,),
            )
            enviados = 0
            for viaje in cursor.fetchall():
                mensaje = f"Mañana arranca tu viaje a {viaje['nombre_ciudad']}."
                if viaje["primera"]:
                    mensaje += f" Primera actividad: {viaje['primera']}."
                enviados += self._avisar_participantes(
                    cursor, viaje["id_itinerario"], "Recordatorio del viaje",
                    f"Mañana viajás a {viaje['nombre_ciudad']}", mensaje, ahora)
            return enviados
        return {"recordatorios_de_viaje": self._ejecutar(trabajo)}

    def avisar_clima(self, id_itinerario, titulo, mensaje, ahora):
        return self._ejecutar(
            lambda cursor: self._avisar_participantes(cursor, id_itinerario, "Clima en el destino", titulo, mensaje, ahora, "clima"))

    def promociones_por_vencer(self, fecha_fin, ahora):
        def trabajo(cursor):
            cursor.execute(
                "SELECT pr.id_promocion, pr.titulo_promo, pr.fecha_fin, ca.id_usuario_responsable "
                "FROM PROMOCIONES pr JOIN COMERCIOS_ALIADOS ca ON ca.cuit = pr.cuit "
                "WHERE pr.estado = 'Activa' AND pr.fecha_fin = %s",
                (fecha_fin,),
            )
            enviados = 0
            for promo in cursor.fetchall():
                if notificar(cursor, promo["id_usuario_responsable"], "Promociones por vencer", "Comercio",
                             "Tu promoción está por vencer",
                             f"{promo['titulo_promo']} vence el {promo['fecha_fin'].strftime('%d/%m')}.",
                             ahora, f"comercio:promocion:{promo['id_promocion']}", una_vez=True):
                    enviados += 1
            return enviados
        return {"avisos_promociones_por_vencer": self._ejecutar(trabajo)}

    def resumen_semanal(self, desde, ahora):
        def trabajo(cursor):
            cursor.execute(
                "SELECT ca.id_usuario_responsable, "
                "(SELECT COUNT(*) FROM CANJES c WHERE c.cuit = ca.cuit AND c.fecha >= %s) AS generados, "
                "(SELECT COUNT(*) FROM CANJES c WHERE c.cuit = ca.cuit AND c.fecha >= %s "
                " AND c.estado_canje = 'Utilizado') AS validados "
                "FROM COMERCIOS_ALIADOS ca WHERE ca.estado_solicitud = 'Aprobada'",
                (desde, desde),
            )
            enviados = 0
            for comercio in cursor.fetchall():
                mensaje = (f"En los últimos 7 días se generaron {comercio['generados']} códigos "
                           f"y se validaron {comercio['validados']}.")
                if notificar(cursor, comercio["id_usuario_responsable"], "Resumen semanal", "Comercio",
                             "Resumen de la semana", mensaje, ahora, "comercio:canjes", sin_repetir_desde=desde):
                    enviados += 1
            return enviados
        return {"resumenes_semanales": self._ejecutar(trabajo)}

    def resumen_diario_admin(self, inicio_del_dia, ahora):
        def trabajo(cursor):
            cursor.execute(
                "SELECT (SELECT COUNT(*) FROM COMERCIOS_ALIADOS WHERE estado_solicitud = 'Pendiente de revisión') AS solicitudes, "
                "(SELECT COUNT(*) FROM REPORTES_PROMOCION WHERE estado = 'Pendiente') AS reportes, "
                "(SELECT COUNT(*) FROM CONSULTAS_SOPORTE WHERE estado = 'Pendiente') AS consultas"
            )
            pendientes = cursor.fetchone()
            mensaje = (f"Pendientes: {pendientes['solicitudes']} solicitudes de alta, "
                       f"{pendientes['reportes']} reportes de promociones y {pendientes['consultas']} consultas de soporte.")
            cursor.execute(
                "SELECT id_usuario, nombre_completo, mail FROM USUARIOS "
                "WHERE rol = 'Administrador' AND estado_usuario = 'Activo'"
            )
            destinatarios = []
            for admin in cursor.fetchall():
                if notificar(cursor, admin["id_usuario"], "Resumen diario por correo", "Administrador",
                             "Resumen del día", mensaje, ahora, "admin:panel", sin_repetir_desde=inicio_del_dia):
                    destinatarios.append(admin)
            return destinatarios, mensaje
        return self._ejecutar(trabajo)