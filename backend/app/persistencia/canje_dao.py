from datetime import datetime

from app.persistencia.conexion import obtener_conexion
from app.persistencia.notificador import notificar

SUSCRIPCION_ACTIVA = (
    "EXISTS (SELECT 1 FROM SUSCRIPCION_COMERCIO s WHERE s.cuit = ca.cuit AND s.estado = 'Activa' "
    "AND (s.fecha_vencimiento IS NULL OR s.fecha_vencimiento >= %s))"
)
PROMO_VIGENTE = (
    "pr.visible = TRUE AND pr.estado IN ('Activa', 'Programada') AND pr.fecha_inicio <= %s AND pr.fecha_fin >= %s"
)


class CanjeDao:

    def promociones_del_itinerario(self, id_itinerario, hoy):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT da.id_actividad, pr.cuit, pr.id_promocion, pr.titulo_promo, pr.tipo_beneficio, "
                    "pr.porcentaje_descuento, pr.monto_descuento "
                    "FROM DIA_ACT da JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad "
                    "JOIN COMERCIOS_ALIADOS ca ON ca.id_poi = a.id_poi AND ca.estado_solicitud = 'Aprobada' "
                    "JOIN PROMOCIONES pr ON pr.cuit = ca.cuit "
                    f"WHERE da.id_itinerario = %s AND {PROMO_VIGENTE} AND {SUSCRIPCION_ACTIVA} "
                    "ORDER BY da.id_actividad, pr.id_promocion",
                    (id_itinerario, hoy, hoy, hoy),
                )
                return cursor.fetchall()
        finally:
            conexion.close()

    def get_promocion(self, cuit, id_promocion, hoy):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT pr.cuit, pr.id_promocion, pr.titulo_promo, pr.descripcion, pr.tipo_beneficio, "
                    "pr.porcentaje_descuento, pr.monto_descuento, pr.compra_minima, pr.dias_validos, "
                    "pr.fecha_inicio, pr.fecha_fin, pr.cantidad_max_canjes, pr.estado, pr.visible, "
                    "p.nombre AS nombre_local, p.direccion_fisica, ca.estado_solicitud, "
                    f"{SUSCRIPCION_ACTIVA} AS suscripcion_activa "
                    "FROM PROMOCIONES pr JOIN COMERCIOS_ALIADOS ca ON ca.cuit = pr.cuit "
                    "JOIN PUNTO_DE_INTERES p ON p.id_poi = ca.id_poi "
                    "WHERE pr.cuit = %s AND pr.id_promocion = %s",
                    (hoy, cuit, id_promocion),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def get_pendiente(self, id_usuario, cuit, id_promocion, desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT codigo_temporal, fecha FROM CANJES WHERE id_usuario = %s AND cuit = %s "
                    "AND id_promocion = %s AND estado_canje = 'Pendiente' AND fecha > %s "
                    "ORDER BY fecha DESC LIMIT 1",
                    (id_usuario, cuit, id_promocion, desde),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def emitir(self, cuit, id_promocion, id_usuario, ahora, desde, generar_codigo):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT cantidad_max_canjes FROM PROMOCIONES WHERE cuit = %s AND id_promocion = %s FOR UPDATE",
                    (cuit, id_promocion),
                )
                maximo = cursor.fetchone()["cantidad_max_canjes"]
                cursor.execute(
                    "UPDATE CANJES SET estado_canje = 'Expirado' WHERE cuit = %s AND id_promocion = %s "
                    "AND estado_canje = 'Pendiente' AND fecha <= %s",
                    (cuit, id_promocion, desde),
                )
                cursor.execute(
                    "SELECT codigo_temporal, fecha FROM CANJES WHERE id_usuario = %s AND cuit = %s "
                    "AND id_promocion = %s AND estado_canje = 'Pendiente' LIMIT 1",
                    (id_usuario, cuit, id_promocion),
                )
                existente = cursor.fetchone()
                if existente is not None:
                    conexion.commit()
                    return "existente", existente
                cursor.execute(
                    "SELECT COUNT(*) AS usados FROM CANJES WHERE cuit = %s AND id_promocion = %s "
                    "AND estado_canje IN ('Utilizado', 'Pendiente')",
                    (cuit, id_promocion),
                )
                if maximo is not None and cursor.fetchone()["usados"] >= maximo:
                    conexion.commit()
                    return "agotada", None
                while True:
                    codigo = generar_codigo()
                    cursor.execute("SELECT 1 FROM CANJES WHERE codigo_temporal = %s", (codigo,))
                    if cursor.fetchone() is None:
                        break
                cursor.execute(
                    "INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
                    "VALUES (%s, 'Pendiente', %s, %s, %s, %s)",
                    (codigo, ahora, cuit, id_promocion, id_usuario),
                )
            conexion.commit()
            return "nuevo", {"codigo_temporal": codigo, "fecha": ahora}
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def validar(self, cuit, codigo, desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT c.id_canje, c.estado_canje, c.fecha, pr.titulo_promo, pr.descripcion, pr.tipo_beneficio, "
                    "pr.porcentaje_descuento, pr.monto_descuento, pr.compra_minima, pr.dias_validos "
                    "FROM CANJES c JOIN PROMOCIONES pr ON pr.cuit = c.cuit AND pr.id_promocion = c.id_promocion "
                    "WHERE c.codigo_temporal = %s AND c.cuit = %s FOR UPDATE",
                    (codigo, cuit),
                )
                canje = cursor.fetchone()
                if canje is None:
                    conexion.commit()
                    return "invalido", None
                if canje["estado_canje"] == "Utilizado":
                    conexion.commit()
                    return "utilizado", canje
                if canje["estado_canje"] == "Expirado" or canje["fecha"] <= desde:
                    cursor.execute("UPDATE CANJES SET estado_canje = 'Expirado' WHERE id_canje = %s", (canje["id_canje"],))
                    conexion.commit()
                    return "vencido", canje
                cursor.execute("UPDATE CANJES SET estado_canje = 'Utilizado' WHERE id_canje = %s", (canje["id_canje"],))
                cursor.execute("SELECT id_usuario_responsable FROM COMERCIOS_ALIADOS WHERE cuit = %s", (cuit,))
                notificar(cursor, cursor.fetchone()["id_usuario_responsable"], "Cada canje validado", "Comercio",
                          "Código validado", f"{codigo} · {canje['titulo_promo']}", datetime.now(), "comercio:canjes")
            conexion.commit()
            return "valido", canje
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def ultimos_canjes(self, cuit, desde, limite):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT c.codigo_temporal, c.fecha, pr.titulo_promo, "
                    "CASE WHEN c.estado_canje = 'Pendiente' AND c.fecha <= %s THEN 'Expirado' "
                    "ELSE c.estado_canje END AS estado_canje "
                    "FROM CANJES c JOIN PROMOCIONES pr ON pr.cuit = c.cuit AND pr.id_promocion = c.id_promocion "
                    "WHERE c.cuit = %s ORDER BY c.fecha DESC LIMIT %s",
                    (desde, cuit, limite),
                )
                return cursor.fetchall()
        finally:
            conexion.close()