from app.persistencia.conexion import obtener_conexion


class TareasDao:

    def actualizar_promociones(self, hoy):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                finalizadas = cursor.execute(
                    "UPDATE PROMOCIONES SET estado = 'Finalizada' "
                    "WHERE estado IN ('Activa', 'Programada') AND fecha_fin < %s",
                    (hoy,),
                )
                activadas = cursor.execute(
                    "UPDATE PROMOCIONES SET estado = 'Activa' WHERE estado = 'Programada' AND fecha_inicio <= %s",
                    (hoy,),
                )
            conexion.commit()
            return {"promociones_activadas": activadas, "promociones_finalizadas": finalizadas}
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def expirar_canjes(self, desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                expirados = cursor.execute(
                    "UPDATE CANJES SET estado_canje = 'Expirado' WHERE estado_canje = 'Pendiente' AND fecha <= %s",
                    (desde,),
                )
            conexion.commit()
            return {"canjes_expirados": expirados}
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()