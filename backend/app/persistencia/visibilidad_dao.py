from app.persistencia.conexion import obtener_conexion


class VisibilidadDao:

    def actualizar_estados(self, cuit, hoy):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE PROMOCIONES SET estado = 'Finalizada' "
                    "WHERE cuit = %s AND estado IN ('Activa', 'Programada') AND fecha_fin < %s",
                    (cuit, hoy),
                )
                cursor.execute(
                    "UPDATE PROMOCIONES SET estado = 'Activa' "
                    "WHERE cuit = %s AND estado = 'Programada' AND fecha_inicio <= %s",
                    (cuit, hoy),
                )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def listar(self, cuit):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT pr.id_promocion, pr.titulo_promo, pr.descripcion, pr.tipo_beneficio, pr.porcentaje_descuento, "
                    "pr.monto_descuento, pr.fecha_inicio, pr.fecha_fin, pr.cantidad_max_canjes, pr.estado, pr.visible, "
                    "(SELECT COUNT(*) FROM CANJES c WHERE c.cuit = pr.cuit AND c.id_promocion = pr.id_promocion "
                    " AND c.estado_canje = 'Utilizado') AS cantidad_canjes "
                    "FROM PROMOCIONES pr WHERE pr.cuit = %s ORDER BY pr.fecha_inicio DESC, pr.id_promocion DESC",
                    (cuit,),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def cambiar_visibilidad(self, cuit, id_promocion, visible, hoy):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT estado, fecha_fin, visible FROM PROMOCIONES WHERE cuit = %s AND id_promocion = %s FOR UPDATE",
                    (cuit, id_promocion),
                )
                promocion = cursor.fetchone()
                if promocion is None:
                    conexion.commit()
                    return "inexistente"
                if promocion["estado"] not in ("Activa", "Programada") or promocion["fecha_fin"] < hoy:
                    conexion.commit()
                    return promocion["estado"]
                cursor.execute(
                    "UPDATE PROMOCIONES SET visible = %s WHERE cuit = %s AND id_promocion = %s",
                    (visible, cuit, id_promocion),
                )
            conexion.commit()
            return "ok"
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()