from app.persistencia.conexion import obtener_conexion


class LiquidacionDao:

    def bloquear_grupo(self, cursor, id_grupo):
        cursor.execute("SELECT id_grupo FROM GRUPO_VIAJE WHERE id_grupo = %s FOR UPDATE", (id_grupo,))

    def balances(self, cursor, id_grupo):
        cursor.execute(
            "SELECT u.id_usuario, u.nombre_completo, "
            "(SELECT COALESCE(SUM(g.monto), 0) FROM GASTOS g "
            " WHERE g.id_grupo = gu.id_grupo AND g.id_usuario_pagador = u.id_usuario AND g.estado = 'Activo') AS total_pagado, "
            "(SELECT COALESCE(SUM(p.monto_asignado), 0) FROM GASTO_PARTICIPANTE p JOIN GASTOS g ON g.id_gasto = p.id_gasto "
            " WHERE g.id_grupo = gu.id_grupo AND p.id_usuario = u.id_usuario AND g.estado = 'Activo') AS total_asignado "
            "FROM GRUPOS_USUARIO gu JOIN USUARIOS u ON u.id_usuario = gu.id_usuario "
            "WHERE gu.id_grupo = %s ORDER BY u.id_usuario",
            (id_grupo,),
        )
        return cursor.fetchall()

    def liquidaciones(self, cursor, id_grupo):
        cursor.execute(
            "SELECT id_liquidacion, monto, fecha_pago, estado, id_usuario_deudor, id_usuario_acreedor "
            "FROM LIQUIDACIONES WHERE id_grupo = %s ORDER BY id_liquidacion",
            (id_grupo,),
        )
        return cursor.fetchall()

    def calcular_y_registrar(self, id_grupo, calcular_pagos):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                self.bloquear_grupo(cursor, id_grupo)
                integrantes = self.balances(cursor, id_grupo)
                existentes = self.liquidaciones(cursor, id_grupo)
                necesarios = calcular_pagos(integrantes, [l for l in existentes if l["estado"] == "Pagado"])
                self.sincronizar(cursor, id_grupo, necesarios, [l for l in existentes if l["estado"] == "Pendiente"])
                liquidaciones = self.liquidaciones(cursor, id_grupo)
            conexion.commit()
            return integrantes, liquidaciones
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def sincronizar(self, cursor, id_grupo, necesarios, pendientes):
        libres = []
        faltan = list(necesarios)
        for liquidacion in pendientes:
            igual = next((n for n in faltan if n[0] == liquidacion["id_usuario_deudor"] and n[1] == liquidacion["id_usuario_acreedor"]), None)
            if igual is None:
                libres.append(liquidacion)
                continue
            faltan.remove(igual)
            if liquidacion["monto"] != igual[2]:
                cursor.execute("UPDATE LIQUIDACIONES SET monto = %s WHERE id_liquidacion = %s", (igual[2], liquidacion["id_liquidacion"]))
        for deudor, acreedor, monto in faltan:
            if libres:
                cursor.execute(
                    "UPDATE LIQUIDACIONES SET id_usuario_deudor = %s, id_usuario_acreedor = %s, monto = %s WHERE id_liquidacion = %s",
                    (deudor, acreedor, monto, libres.pop(0)["id_liquidacion"]),
                )
            else:
                cursor.execute(
                    "INSERT INTO LIQUIDACIONES (monto, estado, id_grupo, id_usuario_deudor, id_usuario_acreedor) "
                    "VALUES (%s, 'Pendiente', %s, %s, %s)",
                    (monto, id_grupo, deudor, acreedor),
                )
        for liquidacion in libres:
            if liquidacion["monto"] != 0:
                cursor.execute("UPDATE LIQUIDACIONES SET monto = 0 WHERE id_liquidacion = %s", (liquidacion["id_liquidacion"],))

    def marcar_pagado(self, id_grupo, id_liquidacion, id_usuario, fecha):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                self.bloquear_grupo(cursor, id_grupo)
                cursor.execute(
                    "SELECT id_liquidacion, monto, estado, id_usuario_acreedor FROM LIQUIDACIONES "
                    "WHERE id_liquidacion = %s AND id_grupo = %s FOR UPDATE",
                    (id_liquidacion, id_grupo),
                )
                liquidacion = cursor.fetchone()
                if liquidacion is None or liquidacion["monto"] <= 0:
                    conexion.commit()
                    return "inexistente"
                if liquidacion["id_usuario_acreedor"] != id_usuario:
                    conexion.commit()
                    return "no_acreedor"
                if liquidacion["estado"] == "Pagado":
                    conexion.commit()
                    return "pagado"
                cursor.execute(
                    "UPDATE LIQUIDACIONES SET estado = 'Pagado', fecha_pago = %s WHERE id_liquidacion = %s",
                    (fecha, id_liquidacion),
                )
            conexion.commit()
            return "ok"
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()