import pymysql

from app.persistencia.conexion import obtener_conexion


class GrupoDao:

    def tiene_premium(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM SUSCRIPCIONES WHERE id_usuario = %s AND estado_suscripcion = 'Activa' "
                    "AND fecha_vencimiento >= CURDATE() LIMIT 1",
                    (id_usuario,),
                )
                return cursor.fetchone() is not None
        finally:
            conexion.close()

    def get_ciudad(self, id_ciudad):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT id_ciudad, nombre_ciudad, pais FROM CIUDADES WHERE id_ciudad = %s", (id_ciudad,))
                return cursor.fetchone()
        finally:
            conexion.close()

    def crear(self, id_usuario, datos, codigo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO ITINERARIOS (fecha_inicio, fecha_fin, presupuesto_maximo, estado, id_ciudad, "
                    "id_usuario_creador) VALUES (%s, %s, NULL, 'Pendiente', %s, %s)",
                    (datos["fecha_inicio"], datos["fecha_fin"], datos["id_ciudad"], id_usuario),
                )
                id_itinerario = cursor.lastrowid
                cursor.execute(
                    "INSERT INTO GRUPO_VIAJE (nombre_grupo, codigo_invitacion, descripcion, presupuesto_medio, "
                    "id_itinerario) VALUES (%s, %s, %s, %s, %s)",
                    (datos["nombre_grupo"], codigo, datos["descripcion"], datos["presupuesto_medio"], id_itinerario),
                )
                id_grupo = cursor.lastrowid
                cursor.execute(
                    "INSERT INTO GRUPOS_USUARIO (id_grupo, id_usuario, id_usuario_creador) VALUES (%s, %s, %s)",
                    (id_grupo, id_usuario, id_usuario),
                )
            conexion.commit()
            return id_grupo
        except pymysql.err.IntegrityError:
            conexion.rollback()
            return None
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def get_grupo(self, id_grupo, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT g.id_grupo, g.nombre_grupo, g.descripcion, g.codigo_invitacion, g.presupuesto_medio, "
                    "i.id_itinerario, i.fecha_inicio, i.fecha_fin, c.nombre_ciudad, c.pais, (i.id_usuario_creador = %s) AS soy_creador "
                    "FROM GRUPO_VIAJE g "
                    "JOIN ITINERARIOS i ON i.id_itinerario = g.id_itinerario "
                    "JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
                    "JOIN GRUPOS_USUARIO yo ON yo.id_grupo = g.id_grupo AND yo.id_usuario = %s "
                    "WHERE g.id_grupo = %s",
                    (id_usuario, id_usuario, id_grupo),
                )
                grupo = cursor.fetchone()
                if grupo is None:
                    return None
                cursor.execute(
                    "SELECT u.nombre_completo, (gu.id_usuario = gu.id_usuario_creador) AS es_creador "
                    "FROM GRUPOS_USUARIO gu JOIN USUARIOS u ON u.id_usuario = gu.id_usuario "
                    "WHERE gu.id_grupo = %s ORDER BY es_creador DESC, u.nombre_completo",
                    (id_grupo,),
                )
                grupo = dict(grupo)
                grupo["presupuesto_medio"] = float(grupo["presupuesto_medio"]) if grupo["presupuesto_medio"] is not None else None
                grupo["integrantes"] = [
                    {"nombre_completo": f["nombre_completo"], "es_creador": bool(f["es_creador"])} for f in cursor.fetchall()
                ]
                return grupo
        finally:
            conexion.close()

    
    def listar_viajes(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT i.id_itinerario, i.fecha_inicio, i.fecha_fin, i.estado, c.nombre_ciudad, "
                    "g.id_grupo, g.nombre_grupo, "
                    "(SELECT COUNT(*) FROM DIA_ITINERARIO d WHERE d.id_itinerario = i.id_itinerario) AS cant_dias, "
                    "(SELECT COUNT(*) FROM DIA_ACT da WHERE da.id_itinerario = i.id_itinerario) AS cant_actividades, "
                    "(SELECT COUNT(*) FROM DIA_ACT da WHERE da.id_itinerario = i.id_itinerario "
                    " AND da.estado = 'En votación') AS en_votacion "
                    "FROM ITINERARIOS i JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
                    "LEFT JOIN GRUPO_VIAJE g ON g.id_itinerario = i.id_itinerario "
                    "WHERE (g.id_grupo IS NULL AND i.id_usuario_creador = %s) "
                    "OR g.id_grupo IN (SELECT id_grupo FROM GRUPOS_USUARIO WHERE id_usuario = %s) "
                    "ORDER BY i.fecha_inicio, i.id_itinerario",
                    (id_usuario, id_usuario),
                )
                viajes = cursor.fetchall()
                grupos = [v["id_grupo"] for v in viajes if v["id_grupo"] is not None]
                integrantes = {}
                if grupos:
                    marcas = ", ".join(["%s"] * len(grupos))
                    cursor.execute(
                        "SELECT gu.id_grupo, u.nombre_completo FROM GRUPOS_USUARIO gu "
                        f"JOIN USUARIOS u ON u.id_usuario = gu.id_usuario WHERE gu.id_grupo IN ({marcas}) "
                        "ORDER BY gu.id_usuario = gu.id_usuario_creador DESC, u.nombre_completo",
                        grupos,
                    )
                    for f in cursor.fetchall():
                        integrantes.setdefault(f["id_grupo"], []).append(f["nombre_completo"])
                for v in viajes:
                    v["integrantes"] = integrantes.get(v["id_grupo"], [])
                return viajes
        finally:
            conexion.close()

    def get_por_codigo(self, codigo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT g.id_grupo, g.nombre_grupo, i.fecha_fin, i.estado, i.id_usuario_creador "
                    "FROM GRUPO_VIAJE g JOIN ITINERARIOS i ON i.id_itinerario = g.id_itinerario "
                    "WHERE g.codigo_invitacion = %s",
                    (codigo,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def es_integrante(self, id_grupo, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM GRUPOS_USUARIO WHERE id_grupo = %s AND id_usuario = %s", (id_grupo, id_usuario)
                )
                return cursor.fetchone() is not None
        finally:
            conexion.close()

    def unirse(self, id_grupo, id_usuario, id_creador, titulo, mensaje, fecha):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO GRUPOS_USUARIO (id_grupo, id_usuario, id_usuario_creador) VALUES (%s, %s, %s)",
                    (id_grupo, id_usuario, id_creador),
                )
                cursor.execute("SELECT COUNT(*) AS cantidad FROM GRUPOS_USUARIO WHERE id_grupo = %s", (id_grupo,))
                cantidad = cursor.fetchone()["cantidad"]
                cursor.execute(
                    "SELECT t.id_tipo FROM TIPOS_NOTIFICACION t "
                    "LEFT JOIN CONFIG_NOTIF c ON c.id_tipo = t.id_tipo AND c.id_usuario = %s "
                    "WHERE t.nombre = 'Cambios en el itinerario' AND t.destinatario = 'Viajero' "
                    "AND COALESCE(c.activa, TRUE) = TRUE",
                    (id_creador,),
                )
                tipo = cursor.fetchone()
                if tipo is not None:
                    cursor.execute(
                        "INSERT INTO NOTIFICACIONES (titulo, mensaje, fecha_hora, leida, id_usuario, id_tipo, destino) "
                        "VALUES (%s, %s, %s, FALSE, %s, %s, %s)",
                        (titulo, mensaje.format(cantidad=cantidad), fecha, id_creador, tipo["id_tipo"], f"grupo:{id_grupo}"),
                    )
            conexion.commit()
            return cantidad
        except pymysql.err.IntegrityError:
            conexion.rollback()
            return None
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()