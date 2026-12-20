from app.persistencia.conexion import obtener_conexion


class GastoDao:

    def get_grupo(self, id_grupo, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT g.id_grupo, g.nombre_grupo FROM GRUPO_VIAJE g "
                    "JOIN GRUPOS_USUARIO gu ON gu.id_grupo = g.id_grupo AND gu.id_usuario = %s "
                    "WHERE g.id_grupo = %s",
                    (id_usuario, id_grupo),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def get_integrantes(self, id_grupo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT u.id_usuario, u.nombre_completo FROM GRUPOS_USUARIO gu "
                    "JOIN USUARIOS u ON u.id_usuario = gu.id_usuario WHERE gu.id_grupo = %s "
                    "ORDER BY gu.id_usuario = gu.id_usuario_creador DESC, u.nombre_completo",
                    (id_grupo,),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def get_gastos(self, id_grupo, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT g.id_gasto, g.descripcion, g.monto, g.categoria_gasto, g.fecha, g.id_usuario_pagador, "
                    "u.nombre_completo AS pagador, "
                    "(SELECT COUNT(*) FROM GASTO_PARTICIPANTE p WHERE p.id_gasto = g.id_gasto) AS cantidad_participantes, "
                    "(SELECT p.monto_asignado FROM GASTO_PARTICIPANTE p WHERE p.id_gasto = g.id_gasto AND p.id_usuario = %s) AS mi_parte "
                    "FROM GASTOS g JOIN USUARIOS u ON u.id_usuario = g.id_usuario_pagador "
                    "WHERE g.id_grupo = %s ORDER BY g.fecha DESC, g.id_gasto DESC",
                    (id_usuario, id_grupo),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def registrar(self, id_grupo, descripcion, monto, categoria, fecha, id_pagador, participantes):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO GASTOS (descripcion, monto, categoria_gasto, fecha, id_grupo, id_usuario_pagador) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    (descripcion, monto, categoria, fecha, id_grupo, id_pagador),
                )
                id_gasto = cursor.lastrowid
                cursor.executemany(
                    "INSERT INTO GASTO_PARTICIPANTE (id_gasto, id_usuario, monto_asignado) VALUES (%s, %s, %s)",
                    [(id_gasto, id_usuario, monto_asignado) for id_usuario, monto_asignado in participantes],
                )
            conexion.commit()
            return id_gasto
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()