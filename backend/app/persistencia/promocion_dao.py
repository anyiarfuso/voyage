from app.persistencia.conexion import obtener_conexion


class PromocionDao:

    def get_comercio(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT ca.cuit, ca.razon_social, ca.estado_solicitud, p.nombre AS nombre_local, "
                    "(SELECT s.estado FROM SUSCRIPCION_COMERCIO s WHERE s.cuit = ca.cuit "
                    "ORDER BY s.id_suscripcion_comercio DESC LIMIT 1) AS estado_suscripcion, "
                    "(SELECT s.fecha_vencimiento FROM SUSCRIPCION_COMERCIO s WHERE s.cuit = ca.cuit "
                    "ORDER BY s.id_suscripcion_comercio DESC LIMIT 1) AS vencimiento_suscripcion "
                    "FROM COMERCIOS_ALIADOS ca JOIN PUNTO_DE_INTERES p ON p.id_poi = ca.id_poi "
                    "WHERE ca.id_usuario_responsable = %s",
                    (id_usuario,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def registrar(self, cuit, promocion):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT cuit FROM COMERCIOS_ALIADOS WHERE cuit = %s FOR UPDATE", (cuit,))
                cursor.execute(
                    "SELECT COALESCE(MAX(id_promocion), 0) + 1 AS siguiente FROM PROMOCIONES WHERE cuit = %s",
                    (cuit,),
                )
                id_promocion = cursor.fetchone()["siguiente"]
                cursor.execute(
                    "INSERT INTO PROMOCIONES (cuit, id_promocion, titulo_promo, descripcion, tipo_beneficio, "
                    "porcentaje_descuento, monto_descuento, compra_minima, dias_validos, fecha_inicio, fecha_fin, "
                    "cantidad_max_canjes, estado, visible) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE)",
                    (cuit, id_promocion, promocion["titulo_promo"], promocion["descripcion"], promocion["tipo_beneficio"],
                     promocion["porcentaje_descuento"], promocion["monto_descuento"], promocion["compra_minima"],
                     promocion["dias_validos"], promocion["fecha_inicio"], promocion["fecha_fin"],
                     promocion["cantidad_max_canjes"], promocion["estado"]),
                )
            conexion.commit()
            return id_promocion
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()