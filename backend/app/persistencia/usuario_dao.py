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