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
                    "FROM PREFERENCIAS_USUARIO WHERE id_usuario = %s AND valor IS NOT NULL  "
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
    def existe_mail(self, mail):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT id_usuario FROM USUARIOS WHERE mail = %s", (mail,))
                return cursor.fetchone() is not None
        finally:
            conexion.close()

    def save(self, nombre_completo, mail, contrasenia, rol, telefono, token, vencimiento, fecha_terminos):
        hash_contrasenia = bcrypt.hashpw(contrasenia.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO USUARIOS (nombre_completo, mail, contrasenia, rol, estado_usuario, telefono, "
                    "token_verificacion, vencimiento_token, fecha_aceptacion_terminos) "
                    "VALUES (%s, %s, %s, %s, 'Pendiente de verificación', %s, %s, %s, %s)",
                    (nombre_completo, mail, hash_contrasenia, rol, telefono, token, vencimiento, fecha_terminos),
                )
                id_usuario = cursor.lastrowid
            conexion.commit()
            return id_usuario
        finally:
            conexion.close()

    def get_by_token(self, token):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_usuario, nombre_completo, mail, rol, estado_usuario, vencimiento_token "
                    "FROM USUARIOS WHERE token_verificacion = %s",
                    (token,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def activar(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE USUARIOS SET estado_usuario = 'Activo', token_verificacion = NULL, "
                    "vencimiento_token = NULL WHERE id_usuario = %s",
                    (id_usuario,),
                )
            conexion.commit()
        finally:
            conexion.close()

    def renovar_token(self, id_usuario, token, vencimiento):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE USUARIOS SET token_verificacion = %s, vencimiento_token = %s WHERE id_usuario = %s",
                    (token, vencimiento, id_usuario),
                )
            conexion.commit()
        finally:
            conexion.close()
    def get_by_mail(self, mail):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_usuario, nombre_completo, estado_usuario FROM USUARIOS WHERE mail = %s",
                    (mail,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def actualizar_contrasenia(self, id_usuario, contrasenia):
        hash_contrasenia = bcrypt.hashpw(contrasenia.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE USUARIOS SET contrasenia = %s, token_verificacion = NULL, vencimiento_token = NULL "
                    "WHERE id_usuario = %s",
                    (hash_contrasenia, id_usuario),
                )
            conexion.commit()
        finally:
            conexion.close()
    def get_datos_personales(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT nombre_completo, mail, dni, telefono, telefono_emergencia, foto_perfil "
                    "FROM USUARIOS WHERE id_usuario = %s",
                    (id_usuario,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def mail_de_otra_cuenta(self, mail, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_usuario FROM USUARIOS WHERE mail = %s AND id_usuario <> %s",
                    (mail, id_usuario),
                )
                return cursor.fetchone() is not None
        finally:
            conexion.close()

    def actualizar_datos_personales(self, id_usuario, datos):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE USUARIOS SET nombre_completo = %s, mail = %s, dni = %s, telefono = %s, "
                    "telefono_emergencia = %s WHERE id_usuario = %s",
                    (datos["nombre_completo"], datos["mail"], datos["dni"], datos["telefono"],
                     datos["telefono_emergencia"], id_usuario),
                )
            conexion.commit()
        finally:
            conexion.close()

    def contrasenia_correcta(self, id_usuario, contrasenia):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT contrasenia FROM USUARIOS WHERE id_usuario = %s", (id_usuario,))
                fila = cursor.fetchone()
        finally:
            conexion.close()
        return fila is not None and self._contrasenia_correcta(contrasenia, fila["contrasenia"])
    def actualizar_foto(self, id_usuario, foto_perfil):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE USUARIOS SET foto_perfil = %s WHERE id_usuario = %s",
                    (foto_perfil, id_usuario),
                )
            conexion.commit()
        finally:
            conexion.close()