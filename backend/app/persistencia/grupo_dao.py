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
                    "i.id_itinerario, i.fecha_inicio, i.fecha_fin, c.nombre_ciudad, c.pais "
                    "FROM GRUPO_VIAJE g "
                    "JOIN ITINERARIOS i ON i.id_itinerario = g.id_itinerario "
                    "JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
                    "JOIN GRUPOS_USUARIO yo ON yo.id_grupo = g.id_grupo AND yo.id_usuario = %s "
                    "WHERE g.id_grupo = %s",
                    (id_usuario, id_grupo),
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