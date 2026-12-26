from app.persistencia.conexion import obtener_conexion


class PanelAdminDao:

    def _consultar(self, trabajo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                return trabajo(cursor)
        finally:
            conexion.close()

    def indicadores(self, desde, hasta, anterior_desde, anterior_hasta, dia_referencia):
        def trabajo(cursor):
            cursor.execute(
                "SELECT "
                "(SELECT COUNT(*) FROM USUARIOS WHERE rol = 'Viajero' AND estado_usuario = 'Activo') AS usuarios, "
                "(SELECT COUNT(*) FROM USUARIOS WHERE rol = 'Viajero' AND estado_usuario = 'Activo' "
                " AND fecha_aceptacion_terminos >= %s AND fecha_aceptacion_terminos < %s) AS usuarios_nuevos, "
                "(SELECT COUNT(DISTINCT s.id_usuario) FROM SUSCRIPCIONES s JOIN USUARIOS u ON u.id_usuario = s.id_usuario "
                " JOIN PLANES p ON p.id_plan = s.id_plan "
                " WHERE u.estado_usuario = 'Activo' AND s.estado_suscripcion IN ('Activa', 'Cancelada') "
                " AND s.fecha_inicio <= %s AND s.fecha_vencimiento >= %s AND p.destinatario = 'Viajero') AS premium, "
                "(SELECT COUNT(*) FROM COMERCIOS_ALIADOS WHERE estado_solicitud = 'Aprobada') AS comercios, "
                "(SELECT COUNT(*) FROM COMERCIOS_ALIADOS WHERE resultado = 'Aprobada' "
                " AND fecha_revision >= %s AND fecha_revision < %s) AS comercios_nuevos, "
                "(SELECT COUNT(*) FROM CANJES WHERE estado_canje = 'Utilizado' AND fecha >= %s AND fecha < %s) AS canjes, "
                "(SELECT COUNT(*) FROM CANJES WHERE estado_canje = 'Utilizado' AND fecha >= %s AND fecha < %s) AS canjes_anterior, "
                "(SELECT COUNT(*) FROM PROMOCIONES WHERE estado = 'Activa') AS promociones_activas, "
                "(SELECT COUNT(*) FROM REPORTES_PROMOCION WHERE fecha >= %s AND fecha < %s) AS reportes, "
                "(SELECT COUNT(*) FROM CONSULTAS_SOPORTE WHERE fecha >= %s AND fecha < %s) AS consultas",
                (desde, hasta, dia_referencia, dia_referencia, desde, hasta, desde, hasta, anterior_desde, anterior_hasta,
                 desde, hasta, desde, hasta),
            )
            return cursor.fetchone()
        return self._consultar(trabajo)

    def ingresos(self, desde, hasta):
        def trabajo(cursor):
            cursor.execute(
                "SELECT DATE_FORMAT(fecha_pago, '%%Y-%%m') AS mes, 'suscripciones' AS origen, SUM(precio) AS total "
                "FROM PAGO_SUSCRIPCION WHERE estado_pago = 'Aprobado' AND fecha_pago >= %s AND fecha_pago < %s "
                "GROUP BY DATE_FORMAT(fecha_pago, '%%Y-%%m') "
                "UNION ALL SELECT DATE_FORMAT(fecha_pago, '%%Y-%%m'), 'comercios', SUM(importe) "
                "FROM PAGO_COMERCIO WHERE estado_pago = 'Aprobado' AND fecha_pago >= %s AND fecha_pago < %s "
                "GROUP BY DATE_FORMAT(fecha_pago, '%%Y-%%m') "
                "UNION ALL SELECT DATE_FORMAT(fecha_pago, '%%Y-%%m'), 'publicidad', SUM(importe) "
                "FROM PAGO_PUBLICIDAD WHERE estado_pago = 'Aprobado' AND fecha_pago >= %s AND fecha_pago < %s "
                "GROUP BY DATE_FORMAT(fecha_pago, '%%Y-%%m')",
                (desde, hasta, desde, hasta, desde, hasta),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def planes_vendidos(self, desde, hasta):
        def trabajo(cursor):
            cursor.execute(
                "SELECT p.nombre, COUNT(*) AS cantidad, SUM(ps.precio) AS total "
                "FROM PAGO_SUSCRIPCION ps JOIN SUSCRIPCIONES s ON s.id_suscripcion = ps.id_suscripcion "
                "JOIN PLANES p ON p.id_plan = s.id_plan "
                "WHERE ps.estado_pago = 'Aprobado' AND ps.fecha_pago >= %s AND ps.fecha_pago < %s "
                "GROUP BY p.id_plan, p.nombre ORDER BY total DESC, p.nombre",
                (desde, hasta),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def comercios_con_mas_canjes(self, desde, hasta, limite=5):
        def trabajo(cursor):
            cursor.execute(
                "SELECT c.razon_social AS nombre, COUNT(*) AS cantidad FROM CANJES k "
                "JOIN COMERCIOS_ALIADOS c ON c.cuit = k.cuit "
                "WHERE k.estado_canje = 'Utilizado' AND k.fecha >= %s AND k.fecha < %s "
                "GROUP BY c.cuit, c.razon_social ORDER BY cantidad DESC, nombre LIMIT %s",
                (desde, hasta, limite),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def destinos_mas_elegidos(self, desde, hasta, limite=5):
        def trabajo(cursor):
            cursor.execute(
                "SELECT CONCAT(ci.nombre_ciudad, ', ', ci.pais) AS nombre, COUNT(*) AS cantidad FROM ITINERARIOS i "
                "JOIN CIUDADES ci ON ci.id_ciudad = i.id_ciudad "
                "WHERE i.estado <> 'Cancelado' AND i.fecha_inicio >= %s AND i.fecha_inicio < %s "
                "GROUP BY ci.id_ciudad, ci.nombre_ciudad, ci.pais ORDER BY cantidad DESC, nombre LIMIT %s",
                (desde, hasta, limite),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def para_revisar(self):
        def trabajo(cursor):
            cursor.execute(
                "SELECT (SELECT COUNT(*) FROM COMERCIOS_ALIADOS WHERE estado_solicitud = 'Pendiente de revisión') AS altas, "
                "(SELECT COUNT(*) FROM SOLICITUDES_LOCAL WHERE estado = 'Pendiente') AS locales"
            )
            pendientes = cursor.fetchone()
            cursor.execute(
                "SELECT r.cuit, r.id_promocion, p.titulo_promo, c.razon_social, COUNT(*) AS reportes "
                "FROM REPORTES_PROMOCION r JOIN PROMOCIONES p ON p.cuit = r.cuit AND p.id_promocion = r.id_promocion "
                "JOIN COMERCIOS_ALIADOS c ON c.cuit = r.cuit WHERE r.estado = 'Pendiente' "
                "GROUP BY r.cuit, r.id_promocion, p.titulo_promo, c.razon_social HAVING COUNT(*) >= 3 "
                "ORDER BY reportes DESC"
            )
            return pendientes, cursor.fetchall()
        return self._consultar(trabajo)
    def canjes_diarios(self, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT k.cuit, k.id_promocion, DATE(k.fecha) AS dia, COUNT(*) AS cantidad, p.titulo_promo, c.razon_social "
                "FROM CANJES k JOIN PROMOCIONES p ON p.cuit = k.cuit AND p.id_promocion = k.id_promocion "
                "JOIN COMERCIOS_ALIADOS c ON c.cuit = k.cuit "
                "WHERE k.fecha >= %s AND k.estado_canje IN ('Utilizado', 'Pendiente') "
                "GROUP BY k.cuit, k.id_promocion, DATE(k.fecha), p.titulo_promo, c.razon_social",
                (desde,),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)
    def promocion(self, cuit, id_promocion):
        def trabajo(cursor):
            cursor.execute(
                "SELECT p.titulo_promo, p.estado, c.razon_social FROM PROMOCIONES p JOIN COMERCIOS_ALIADOS c ON c.cuit = p.cuit "
                "WHERE p.cuit = %s AND p.id_promocion = %s",
                (cuit, id_promocion),
            )
            return cursor.fetchone()
        return self._consultar(trabajo)

    def canjes_de_promocion(self, cuit, id_promocion, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT fecha, id_usuario FROM CANJES WHERE cuit = %s AND id_promocion = %s AND fecha >= %s "
                "AND estado_canje IN ('Utilizado', 'Pendiente')",
                (cuit, id_promocion, desde),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)

    def reportes_de_promocion(self, cuit, id_promocion, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT fecha, motivo FROM REPORTES_PROMOCION WHERE cuit = %s AND id_promocion = %s AND fecha >= %s",
                (cuit, id_promocion, desde),
            )
            return cursor.fetchall()
        return self._consultar(trabajo)
    def reportes_recientes(self, semana, desde):
        def trabajo(cursor):
            cursor.execute(
                "SELECT r.cuit, r.id_promocion, p.titulo_promo, c.razon_social, "
                "SUM(r.fecha >= %s) AS semana, SUM(r.fecha < %s) AS anteriores "
                "FROM REPORTES_PROMOCION r JOIN PROMOCIONES p ON p.cuit = r.cuit AND p.id_promocion = r.id_promocion "
                "JOIN COMERCIOS_ALIADOS c ON c.cuit = r.cuit WHERE r.fecha >= %s "
                "GROUP BY r.cuit, r.id_promocion, p.titulo_promo, c.razon_social",
                (semana, semana, desde),
            )
            return [{**f, "semana": int(f["semana"] or 0), "anteriores": int(f["anteriores"] or 0)} for f in cursor.fetchall()]
        return self._consultar(trabajo)
    def datos_para_perfiles(self, hoy):
        def trabajo(cursor):
            cursor.execute("SELECT nombre_categoria FROM CATEGORIAS WHERE activa = 'Sí' ORDER BY id_categoria")
            categorias = [f["nombre_categoria"] for f in cursor.fetchall()]
            cursor.execute(
                "SELECT u.id_usuario, EXISTS (SELECT 1 FROM SUSCRIPCIONES s JOIN PLANES p ON p.id_plan = s.id_plan "
                "WHERE s.id_usuario = u.id_usuario AND s.estado_suscripcion IN ('Activa', 'Cancelada') "
                "AND s.fecha_vencimiento >= %s AND p.destinatario = 'Viajero') AS premium "
                "FROM USUARIOS u WHERE u.rol = 'Viajero' AND u.estado_usuario = 'Activo'",
                (hoy,),
            )
            viajeros = {f["id_usuario"]: {"id_usuario": f["id_usuario"], "preferencias": {}, "actividades": {},
                                          "viajes": 0, "viajes_grupales": 0, "premium": bool(f["premium"])}
                        for f in cursor.fetchall()}
            cursor.execute(
                "SELECT pu.id_usuario, pu.tipo_preferencia, pu.valor, c.nombre_categoria FROM PREFERENCIAS_USUARIO pu "
                "LEFT JOIN CATEGORIAS c ON c.id_categoria = pu.id_categoria WHERE pu.valor IS NOT NULL"
            )
            for f in cursor.fetchall():
                v = viajeros.get(f["id_usuario"])
                if v is None:
                    continue
                if f["tipo_preferencia"] == "Categoría de interés" and f["nombre_categoria"]:
                    v["preferencias"][f["nombre_categoria"]] = f["valor"]
                elif f["tipo_preferencia"] == "Presupuesto":
                    v["presupuesto"] = f["valor"]
                elif f["tipo_preferencia"] == "Ritmo de viaje":
                    v["ritmo"] = f["valor"]
            participaciones = (
                "SELECT i.id_itinerario, i.id_usuario_creador AS id_usuario, FALSE AS grupal FROM ITINERARIOS i "
                "LEFT JOIN GRUPO_VIAJE g ON g.id_itinerario = i.id_itinerario WHERE g.id_grupo IS NULL AND i.estado <> 'Cancelado' "
                "UNION SELECT g.id_itinerario, gu.id_usuario, TRUE FROM GRUPO_VIAJE g "
                "JOIN GRUPOS_USUARIO gu ON gu.id_grupo = g.id_grupo JOIN ITINERARIOS i ON i.id_itinerario = g.id_itinerario "
                "WHERE i.estado <> 'Cancelado'"
            )
            cursor.execute(f"SELECT id_usuario, COUNT(*) AS viajes, SUM(grupal) AS grupales FROM ({participaciones}) x GROUP BY id_usuario")
            for f in cursor.fetchall():
                v = viajeros.get(f["id_usuario"])
                if v is not None:
                    v["viajes"], v["viajes_grupales"] = f["viajes"], int(f["grupales"] or 0)
            cursor.execute(
                f"SELECT x.id_usuario, c.nombre_categoria, COUNT(*) AS cantidad FROM ({participaciones}) x "
                "JOIN DIA_ACT da ON da.id_itinerario = x.id_itinerario AND (da.estado IS NULL OR da.estado <> 'Rechazada') "
                "JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
                "JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi JOIN CATEGORIAS c ON c.id_categoria = p.id_categoria "
                "GROUP BY x.id_usuario, c.nombre_categoria"
            )
            for f in cursor.fetchall():
                v = viajeros.get(f["id_usuario"])
                if v is not None:
                    v["actividades"][f["nombre_categoria"]] = f["cantidad"]
            return list(viajeros.values()), categorias
        return self._consultar(trabajo)
    def nombre_administrador(self, id_usuario):
        def trabajo(cursor):
            cursor.execute("SELECT nombre_completo FROM USUARIOS WHERE id_usuario = %s", (id_usuario,))
            fila = cursor.fetchone()
            return fila["nombre_completo"] if fila else ""
        return self._consultar(trabajo)