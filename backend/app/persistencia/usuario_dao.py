import bcrypt
from app.dominio.suscripcion import Suscripcion
from app.dominio.usuario import Usuario
from app.persistencia.conexion import obtener_conexion


class UsuarioDao:

    def get_one(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_usuario, nombre_completo FROM USUARIOS WHERE id_usuario = %s",
                    (id_usuario,),
                )
                fila = cursor.fetchone()
                if fila is None:
                    return None
                u = Usuario(fila["id_usuario"], fila["nombre_completo"])

                cursor.execute(
                    "SELECT id_suscripcion, fecha_vencimiento, estado_suscripcion "
                    "FROM SUSCRIPCIONES WHERE id_usuario = %s",
                    (id_usuario,),
                )
                for s in cursor.fetchall():
                    u.agregar_suscripcion(
                        Suscripcion(s["id_suscripcion"], s["fecha_vencimiento"], s["estado_suscripcion"])
                    )
                return u
        finally:
            conexion.close()
    def get_by_credenciales(self, mail, contrasenia):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_usuario, nombre_completo, contrasenia, rol, estado_usuario "
                    "FROM USUARIOS WHERE mail = %s",
                    (mail,),
                )
                fila = cursor.fetchone()
        finally:
            conexion.close()

        if fila is None or not self._contrasenia_correcta(contrasenia, fila["contrasenia"]):
            return None
        return Usuario(fila["id_usuario"], fila["nombre_completo"], fila["rol"], fila["estado_usuario"])

    def _contrasenia_correcta(self, contrasenia, hash_guardado):
        try:
            return bcrypt.checkpw(contrasenia.encode("utf-8"), hash_guardado.encode("utf-8"))
        except ValueError:
            return False
    def get_preferencias(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT tipo_preferencia, preferencia, valor "
                    "FROM PREFERENCIAS_USUARIO WHERE id_usuario = %s "
                    "ORDER BY tipo_preferencia, id_preferencia",
                    (id_usuario,),
                )
                return [dict(f) for f in cursor.fetchall()]
        finally:
            conexion.close()

    def get_itinerarios(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT i.id_itinerario, i.fecha_inicio, i.fecha_fin, i.estado "
                    "FROM ITINERARIOS i "
                    "WHERE i.id_usuario_creador = %s "
                    "OR i.id_itinerario IN ("
                    "SELECT g.id_itinerario FROM GRUPO_VIAJE g "
                    "JOIN GRUPOS_USUARIO gu ON gu.id_grupo = g.id_grupo "
                    "WHERE gu.id_usuario = %s) "
                    "ORDER BY i.fecha_inicio DESC",
                    (id_usuario, id_usuario),
                )
                return [dict(f) for f in cursor.fetchall()]
        finally:
            conexion.close()

    def tiene_comercio_aliado(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT cuit FROM COMERCIOS_ALIADOS WHERE id_usuario_responsable = %s",
                    (id_usuario,),
                )
                return cursor.fetchone() is not None
        finally:
            conexion.close()