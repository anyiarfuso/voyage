from app.persistencia.conexion import obtener_conexion


class ComercioDao:

    def buscar_locales(self, texto):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT p.id_poi, p.nombre, p.direccion_fisica, p.latitud, p.longitud, c.nombre_ciudad, "
                    "cat.nombre_categoria, "
                    "EXISTS (SELECT 1 FROM COMERCIOS_ALIADOS ca WHERE ca.id_poi = p.id_poi "
                    "AND ca.estado_solicitud <> 'Rechazada') AS vinculado "
                    "FROM PUNTO_DE_INTERES p JOIN CIUDADES c ON c.id_ciudad = p.id_ciudad "
                    "LEFT JOIN CATEGORIAS cat ON cat.id_categoria = p.id_categoria "
                    "WHERE p.nombre LIKE %s ORDER BY p.nombre LIMIT 20",
                    ("%" + texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%",),
                )
                locales = []
                for f in cursor.fetchall():
                    f = dict(f)
                    f["latitud"] = float(f["latitud"])
                    f["longitud"] = float(f["longitud"])
                    f["vinculado"] = bool(f["vinculado"])
                    locales.append(f)
                return locales
        finally:
            conexion.close()

    def get_local(self, id_poi):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT p.id_poi, p.nombre, p.direccion_fisica, c.nombre_ciudad "
                    "FROM PUNTO_DE_INTERES p JOIN CIUDADES c ON c.id_ciudad = p.id_ciudad WHERE p.id_poi = %s",
                    (id_poi,),
                )
                return cursor.fetchone()
        finally:
            conexion.close()

    def local_vinculado(self, id_poi):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT cuit FROM COMERCIOS_ALIADOS WHERE id_poi = %s AND estado_solicitud <> 'Rechazada'",
                    (id_poi,),
                )
                return cursor.fetchone() is not None
        finally:
            conexion.close()

    def tiene_comercio(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT cuit FROM COMERCIOS_ALIADOS WHERE id_usuario_responsable = %s", (id_usuario,))
                return cursor.fetchone() is not None
        finally:
            conexion.close()

    def existe_cuit(self, cuit):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT cuit FROM COMERCIOS_ALIADOS WHERE cuit = %s", (cuit,))
                return cursor.fetchone() is not None
        finally:
            conexion.close()

    def get_categorias_activas(self):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_categoria_com, nombre_categoria_com FROM CATEGORIAS_COMERCIO "
                    "WHERE activa = 'Sí' ORDER BY nombre_categoria_com"
                )
                return [dict(f) for f in cursor.fetchall()]
        finally:
            conexion.close()

    def get_planes(self):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_plan, nombre, precio, duracion FROM PLANES "
                    "WHERE destinatario = 'Comercio' ORDER BY duracion"
                )
                planes = []
                for f in cursor.fetchall():
                    f = dict(f)
                    f["precio"] = float(f["precio"])
                    planes.append(f)
                return planes
        finally:
            conexion.close()

    def registrar_alta(self, datos, id_usuario, fecha, pago):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO COMERCIOS_ALIADOS (cuit, razon_social, telefono, mail_facturacion, condicion_iva, "
                    "domicilio_fiscal, estado_solicitud, fecha_aceptacion_contrato, id_poi, id_categoria_com, "
                    "id_usuario_responsable) VALUES (%s, %s, %s, %s, %s, %s, 'Pendiente de revisión', %s, %s, %s, %s)",
                    (datos["cuit"], datos["razon_social"], datos["telefono"], datos["mail_facturacion"],
                     datos["condicion_iva"], datos["domicilio_fiscal"], fecha, datos["id_poi"],
                     datos["id_categoria_com"], id_usuario),
                )
                cursor.execute(
                    "INSERT INTO SUSCRIPCION_COMERCIO (estado, cuit, id_plan) VALUES ('Pendiente', %s, %s)",
                    (datos["cuit"], datos["id_plan"]),
                )
                id_suscripcion = cursor.lastrowid
                cursor.execute(
                    "INSERT INTO PAGO_COMERCIO (id_suscripcion_comercio, nro_pago, fecha_pago, importe, "
                    "id_transaccion_mp, estado_pago) VALUES (%s, 1, %s, %s, %s, %s)",
                    (id_suscripcion, fecha, pago["importe"], pago["id_transaccion_mp"], pago["estado_pago"]),
                )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()