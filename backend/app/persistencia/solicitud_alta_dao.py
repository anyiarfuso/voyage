from app.persistencia.conexion import obtener_conexion

ESTADOS_PAGO_VISIBLES = ("Aprobado", "Reintegrado", "Reintegro pendiente")

CONSULTA_BASE = (
    "SELECT ca.cuit, ca.razon_social, ca.telefono, ca.mail_facturacion, ca.estado_solicitud, "
    "ca.fecha_aceptacion_contrato, ca.fecha_revision, ca.resultado, ca.motivo_rechazo, "
    "p.nombre AS nombre_local, p.direccion_fisica, p.latitud, p.longitud, ci.nombre_ciudad, "
    "cc.nombre_categoria_com, pl.nombre AS nombre_plan, pl.precio, pl.duracion, "
    "s.id_suscripcion_comercio, s.estado AS estado_suscripcion, "
    "pc.nro_pago, pc.estado_pago, pc.importe, pc.id_transaccion_mp, "
    "u.id_usuario AS id_responsable, u.nombre_completo AS responsable, u.mail AS mail_responsable "
    "FROM COMERCIOS_ALIADOS ca "
    "JOIN PUNTO_DE_INTERES p ON p.id_poi = ca.id_poi "
    "JOIN CIUDADES ci ON ci.id_ciudad = p.id_ciudad "
    "JOIN CATEGORIAS_COMERCIO cc ON cc.id_categoria_com = ca.id_categoria_com "
    "JOIN USUARIOS u ON u.id_usuario = ca.id_usuario_responsable "
    "JOIN SUSCRIPCION_COMERCIO s ON s.cuit = ca.cuit "
    "JOIN PLANES pl ON pl.id_plan = s.id_plan "
    "JOIN PAGO_COMERCIO pc ON pc.id_suscripcion_comercio = s.id_suscripcion_comercio "
    "AND pc.nro_pago = (SELECT MAX(nro_pago) FROM PAGO_COMERCIO WHERE id_suscripcion_comercio = s.id_suscripcion_comercio) "
    "WHERE s.id_suscripcion_comercio = (SELECT MIN(id_suscripcion_comercio) FROM SUSCRIPCION_COMERCIO WHERE cuit = ca.cuit) "
    "AND pc.estado_pago IN (%s, %s, %s) "
)


def formatear(fila):
    fila = dict(fila)
    fila["precio"] = float(fila["precio"])
    fila["importe"] = float(fila["importe"])
    fila["latitud"] = float(fila["latitud"])
    fila["longitud"] = float(fila["longitud"])
    return fila


class SolicitudAltaDao:

    def listar(self, estado, texto):
        sql = CONSULTA_BASE
        parametros = list(ESTADOS_PAGO_VISIBLES)
        if estado:
            sql += "AND ca.estado_solicitud = %s "
            parametros.append(estado)
        if texto:
            patron = "%" + texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
            sql += "AND (ca.razon_social LIKE %s OR REPLACE(ca.cuit, '-', '') LIKE %s) "
            parametros += [patron, patron.replace("-", "")]
        sql += "ORDER BY ca.fecha_aceptacion_contrato DESC LIMIT 200"
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(sql, parametros)
                return [formatear(f) for f in cursor.fetchall()]
        finally:
            conexion.close()

    def contar_pendientes(self):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) AS cantidad FROM (" + CONSULTA_BASE + "AND ca.estado_solicitud = 'Pendiente de revisión') x",
                    ESTADOS_PAGO_VISIBLES,
                )
                return cursor.fetchone()["cantidad"]
        finally:
            conexion.close()

    def get_solicitud(self, cuit):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(CONSULTA_BASE + "AND ca.cuit = %s", (*ESTADOS_PAGO_VISIBLES, cuit))
                fila = cursor.fetchone()
                return formatear(fila) if fila else None
        finally:
            conexion.close()

    def registrar_revision(self, solicitud, id_admin, fecha, resultado, motivo, fecha_inicio, fecha_vencimiento):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE COMERCIOS_ALIADOS SET estado_solicitud = %s, resultado = %s, motivo_rechazo = %s, "
                    "id_admin_revisor = %s, fecha_revision = %s "
                    "WHERE cuit = %s AND estado_solicitud = 'Pendiente de revisión'",
                    (resultado, resultado, motivo, id_admin, fecha, solicitud["cuit"]),
                )
                if cursor.rowcount == 0:
                    conexion.rollback()
                    return False
                if resultado == "Aprobada":
                    cursor.execute(
                        "UPDATE SUSCRIPCION_COMERCIO SET estado = 'Activa', fecha_inicio = %s, fecha_vencimiento = %s "
                        "WHERE id_suscripcion_comercio = %s",
                        (fecha_inicio, fecha_vencimiento, solicitud["id_suscripcion_comercio"]),
                    )
                else:
                    cursor.execute(
                        "UPDATE SUSCRIPCION_COMERCIO SET estado = 'Cancelada' WHERE id_suscripcion_comercio = %s",
                        (solicitud["id_suscripcion_comercio"],),
                    )
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def actualizar_pago(self, solicitud, estado_pago):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "UPDATE PAGO_COMERCIO SET estado_pago = %s WHERE id_suscripcion_comercio = %s AND nro_pago = %s",
                    (estado_pago, solicitud["id_suscripcion_comercio"], solicitud["nro_pago"]),
                )
            conexion.commit()
        finally:
            conexion.close()

    def notificar_comercio(self, id_usuario, titulo, mensaje, fecha):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT t.id_tipo FROM TIPOS_NOTIFICACION t "
                    "LEFT JOIN CONFIG_NOTIF c ON c.id_tipo = t.id_tipo AND c.id_usuario = %s "
                    "WHERE t.nombre = 'Respuesta de Vyntex' AND t.destinatario = 'Comercio' "
                    "AND COALESCE(c.activa, TRUE) = TRUE",
                    (id_usuario,),
                )
                tipo = cursor.fetchone()
                if tipo is None:
                    return False
                cursor.execute(
                    "INSERT INTO NOTIFICACIONES (titulo, mensaje, fecha_hora, leida, id_usuario, id_tipo, destino) "
                    "VALUES (%s, %s, %s, FALSE, %s, %s, %s)",
                    (titulo, mensaje, fecha, id_usuario, tipo["id_tipo"], "comercio:panel"),
                )
            conexion.commit()
            return True
        finally:
            conexion.close()