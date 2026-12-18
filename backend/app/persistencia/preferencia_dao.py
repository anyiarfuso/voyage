from app.persistencia.conexion import obtener_conexion

CATEGORIA = "Categoría de interés"


class PreferenciaDao:

    def get_categorias_activas(self):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_categoria, nombre_categoria FROM CATEGORIAS "
                    "WHERE activa = 'Sí' ORDER BY id_categoria"
                )
                return [dict(f) for f in cursor.fetchall()]
        finally:
            conexion.close()

    def get_preferencias(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_preferencia, tipo_preferencia, preferencia, valor, id_categoria "
                    "FROM PREFERENCIAS_USUARIO WHERE id_usuario = %s AND valor IS NOT NULL "
                    "ORDER BY id_preferencia",
                    (id_usuario,),
                )
                return [dict(f) for f in cursor.fetchall()]
        finally:
            conexion.close()

    def get_edad(self, id_usuario):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT edad FROM USUARIOS WHERE id_usuario = %s", (id_usuario,))
                fila = cursor.fetchone()
                return fila["edad"] if fila else None
        finally:
            conexion.close()

    def guardar(self, id_usuario, niveles, presupuesto, ritmo, edad):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_preferencia, tipo_preferencia, id_categoria "
                    "FROM PREFERENCIAS_USUARIO WHERE id_usuario = %s",
                    (id_usuario,),
                )
                existentes = cursor.fetchall()
                siguiente = max([f["id_preferencia"] for f in existentes], default=0) + 1
                por_categoria = {f["id_categoria"]: f["id_preferencia"] for f in existentes if f["tipo_preferencia"] == CATEGORIA}
                por_tipo = {f["tipo_preferencia"]: f["id_preferencia"] for f in existentes if f["tipo_preferencia"] != CATEGORIA}

                for id_categoria, id_preferencia in por_categoria.items():
                    if id_categoria not in niveles:
                        self._actualizar(cursor, id_usuario, id_preferencia, None)

                for id_categoria, (nombre, nivel) in niveles.items():
                    if id_categoria in por_categoria:
                        self._actualizar(cursor, id_usuario, por_categoria[id_categoria], nivel)
                    else:
                        self._insertar(cursor, id_usuario, siguiente, nombre, CATEGORIA, nivel, id_categoria)
                        siguiente += 1

                for tipo, nombre, valor in [("Presupuesto", "Presupuesto diario", presupuesto),
                                            ("Ritmo de viaje", "Ritmo de caminata", ritmo)]:
                    if tipo in por_tipo:
                        self._actualizar(cursor, id_usuario, por_tipo[tipo], valor)
                    else:
                        self._insertar(cursor, id_usuario, siguiente, nombre, tipo, valor, None)
                        siguiente += 1

                cursor.execute("UPDATE USUARIOS SET edad = %s WHERE id_usuario = %s", (edad, id_usuario))
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def _actualizar(self, cursor, id_usuario, id_preferencia, valor):
        cursor.execute(
            "UPDATE PREFERENCIAS_USUARIO SET valor = %s WHERE id_usuario = %s AND id_preferencia = %s",
            (valor, id_usuario, id_preferencia),
        )

    def _insertar(self, cursor, id_usuario, id_preferencia, preferencia, tipo, valor, id_categoria):
        cursor.execute(
            "INSERT INTO PREFERENCIAS_USUARIO "
            "(id_usuario, id_preferencia, preferencia, tipo_preferencia, valor, id_categoria) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (id_usuario, id_preferencia, preferencia, tipo, valor, id_categoria),
        )