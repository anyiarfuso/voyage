from app.persistencia.conexion import obtener_conexion

ESTADO_CANJE = (
    "CASE WHEN c.estado_canje = 'Pendiente' AND c.fecha <= %s THEN 'Expirado' ELSE c.estado_canje END"
)


def escapar_like(texto):
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class PanelComercioDao:

    def get_promocion(self, cuit, id_promocion, vencidos_desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_promocion, titulo_promo, descripcion, tipo_beneficio, porcentaje_descuento, monto_descuento, "
                    "compra_minima, dias_validos, fecha_inicio, fecha_fin, cantidad_max_canjes, estado, visible "
                    "FROM PROMOCIONES WHERE cuit = %s AND id_promocion = %s",
                    (cuit, id_promocion),
                )
                promocion = cursor.fetchone()
                if promocion is None:
                    return None, [], []
                cursor.execute(
                    f"SELECT {ESTADO_CANJE} AS estado, COUNT(*) AS cantidad FROM CANJES c "
                    "WHERE c.cuit = %s AND c.id_promocion = %s GROUP BY 1",
                    (vencidos_desde, cuit, id_promocion),
                )
                por_estado = cursor.fetchall()
                cursor.execute(
                    f"SELECT c.codigo_temporal, c.fecha, {ESTADO_CANJE} AS estado FROM CANJES c "
                    "WHERE c.cuit = %s AND c.id_promocion = %s ORDER BY c.fecha DESC LIMIT 5",
                    (vencidos_desde, cuit, id_promocion),
                )
                return promocion, por_estado, cursor.fetchall()
        finally:
            conexion.close()

    def buscar(self, cuit, texto, limite):
        patron = escapar_like(texto)
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_promocion, titulo_promo, tipo_beneficio, porcentaje_descuento, monto_descuento, estado "
                    "FROM PROMOCIONES WHERE cuit = %s AND titulo_promo LIKE %s "
                    "ORDER BY fecha_inicio DESC LIMIT %s",
                    (cuit, f"%{patron}%", limite),
                )
                promociones = cursor.fetchall()
                cursor.execute(
                    "SELECT c.codigo_temporal, c.fecha, c.estado_canje, c.id_promocion, pr.titulo_promo FROM CANJES c "
                    "JOIN PROMOCIONES pr ON pr.cuit = c.cuit AND pr.id_promocion = c.id_promocion "
                    "WHERE c.cuit = %s AND c.codigo_temporal LIKE %s ORDER BY c.fecha DESC LIMIT %s",
                    (cuit, f"%{patron}%", limite),
                )
                return promociones, cursor.fetchall()
        finally:
            conexion.close()

    def canjes_entre(self, cuit, desde, hasta, vencidos_desde, estado, limite, salteo):
        filtro_estado = f" AND {ESTADO_CANJE} = %s" if estado else ""
        parametros = (cuit, desde, hasta) + ((vencidos_desde, estado) if estado else ())
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) AS total FROM CANJES c WHERE c.cuit = %s AND c.fecha >= %s AND c.fecha < %s" + filtro_estado,
                    parametros,
                )
                total = cursor.fetchone()["total"]
                cursor.execute(
                    f"SELECT c.codigo_temporal, c.fecha, {ESTADO_CANJE} AS estado, pr.titulo_promo FROM CANJES c "
                    "JOIN PROMOCIONES pr ON pr.cuit = c.cuit AND pr.id_promocion = c.id_promocion "
                    "WHERE c.cuit = %s AND c.fecha >= %s AND c.fecha < %s" + filtro_estado +
                    " ORDER BY c.fecha DESC, c.id_canje DESC LIMIT %s OFFSET %s",
                    (vencidos_desde,) + parametros + (limite, salteo),
                )
                return total, cursor.fetchall()
        finally:
            conexion.close()

    def contar(self, cuit, desde, hasta, vencidos_desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    f"SELECT {ESTADO_CANJE} AS estado, COUNT(*) AS cantidad FROM CANJES c "
                    "WHERE c.cuit = %s AND c.fecha >= %s AND c.fecha < %s GROUP BY 1",
                    (vencidos_desde, cuit, desde, hasta),
                )
                return {f["estado"]: f["cantidad"] for f in cursor.fetchall()}
        finally:
            conexion.close()

    def sin_usar(self, cuit, vencidos_desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) AS cantidad FROM CANJES WHERE cuit = %s AND estado_canje = 'Pendiente' AND fecha > %s",
                    (cuit, vencidos_desde),
                )
                return cursor.fetchone()["cantidad"]
        finally:
            conexion.close()

    def canjes_por_mes(self, cuit, desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT DATE_FORMAT(fecha, '%%Y-%%m') AS mes, COUNT(*) AS cantidad FROM CANJES "
                    "WHERE cuit = %s AND estado_canje = 'Utilizado' AND fecha >= %s "
                    "GROUP BY DATE_FORMAT(fecha, '%%Y-%%m')",
                    (cuit, desde),
                )
                return {f["mes"]: f["cantidad"] for f in cursor.fetchall()}
        finally:
            conexion.close()

    def clientes(self, cuit, desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_usuario, COUNT(*) AS canjes FROM CANJES "
                    "WHERE cuit = %s AND estado_canje = 'Utilizado' AND fecha >= %s GROUP BY id_usuario",
                    (cuit, desde),
                )
                return {f["id_usuario"]: f["canjes"] for f in cursor.fetchall()}
        finally:
            conexion.close()

    def canjes_por_franja(self, cuit, desde):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT WEEKDAY(fecha) AS dia, HOUR(fecha) AS hora, COUNT(*) AS cantidad FROM CANJES "
                    "WHERE cuit = %s AND estado_canje = 'Utilizado' AND fecha >= %s "
                    "GROUP BY WEEKDAY(fecha), HOUR(fecha)",
                    (cuit, desde),
                )
                return cursor.fetchall()
        finally:
            conexion.close()