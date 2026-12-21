from app.persistencia.conexion import obtener_conexion


class ExportarPdfDao:

    def tiene_premium(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM SUSCRIPCIONES WHERE id_usuario = %s "
                    "AND estado_suscripcion IN ('Activa', 'Cancelada') AND fecha_vencimiento >= CURDATE() LIMIT 1",
                    (id_usuario,),
                )
                return cursor.fetchone() is not None
        finally:
            conexion.close()

    def get_nombre(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT nombre_completo FROM USUARIOS WHERE id_usuario = %s", (id_usuario,))
                return cursor.fetchone()["nombre_completo"]
        finally:
            conexion.close()