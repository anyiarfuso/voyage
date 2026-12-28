import hashlib

import pymysql

from app.persistencia.conexion import obtener_conexion

TABLA_INEXISTENTE = 1146
INICIO_CADENA = "0" * 64


def calcular_huella(anterior, id_usuario, fecha_hora, categoria, detalle, ip):
    texto = "|".join([anterior, str(id_usuario), fecha_hora.strftime("%Y-%m-%d %H:%M:%S"), categoria, detalle, ip or ""])
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def falta_tabla(error):
    return error.args and error.args[0] == TABLA_INEXISTENTE


class AuditoriaDao:

    def anotar(self, id_usuario, categoria, detalle, ip, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT GET_LOCK('voyage_auditoria', 5) AS ok")
                if not cursor.fetchone()["ok"]:
                    return False
                try:
                    cursor.execute("SELECT huella FROM AUDITORIA_ADMIN ORDER BY id_registro DESC LIMIT 1")
                    ultima = cursor.fetchone()
                    anterior = ultima["huella"] if ultima else INICIO_CADENA
                    huella = calcular_huella(anterior, id_usuario, ahora, categoria, detalle, ip)
                    cursor.execute(
                        "INSERT INTO AUDITORIA_ADMIN (id_usuario, fecha_hora, categoria, detalle, ip, huella) "
                        "VALUES (%s, %s, %s, %s, %s, %s)",
                        (id_usuario, ahora, categoria, detalle, ip, huella),
                    )
                    conexion.commit()
                    return True
                finally:
                    cursor.execute("SELECT RELEASE_LOCK('voyage_auditoria')")
        except pymysql.err.ProgrammingError as e:
            if falta_tabla(e):
                return False
            raise
        finally:
            conexion.close()

    def nombre_comercio(self, cuit):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT razon_social FROM COMERCIOS_ALIADOS WHERE cuit = %s", (cuit,))
                fila = cursor.fetchone()
                return fila["razon_social"] if fila else None
        finally:
            conexion.close()

    def listar(self, desde, categoria, id_admin, cantidad, salteo):
        condiciones, parametros = [], []
        if desde is not None:
            condiciones.append("a.fecha_hora >= %s")
            parametros.append(desde)
        if categoria:
            condiciones.append("a.categoria = %s")
            parametros.append(categoria)
        if id_admin:
            condiciones.append("a.id_usuario = %s")
            parametros.append(id_admin)
        donde = ("WHERE " + " AND ".join(condiciones)) if condiciones else ""
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                try:
                    cursor.execute(f"SELECT COUNT(*) AS total FROM AUDITORIA_ADMIN a {donde}", parametros)
                except pymysql.err.ProgrammingError as e:
                    if falta_tabla(e):
                        return [], 0
                    raise
                total = cursor.fetchone()["total"]
                cursor.execute(
                    "SELECT a.id_registro, a.fecha_hora, a.categoria, a.detalle, a.ip, u.nombre_completo "
                    f"FROM AUDITORIA_ADMIN a JOIN USUARIOS u ON u.id_usuario = a.id_usuario {donde} "
                    "ORDER BY a.id_registro DESC LIMIT %s OFFSET %s",
                    parametros + [cantidad, salteo],
                )
                return cursor.fetchall(), total
        finally:
            conexion.close()

    def cadena(self):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                try:
                    cursor.execute(
                        "SELECT id_registro, id_usuario, fecha_hora, categoria, detalle, ip, huella "
                        "FROM AUDITORIA_ADMIN ORDER BY id_registro"
                    )
                except pymysql.err.ProgrammingError as e:
                    if falta_tabla(e):
                        return []
                    raise
                return cursor.fetchall()
        finally:
            conexion.close()

    def administradores(self):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_usuario, nombre_completo FROM USUARIOS WHERE rol = 'Administrador' ORDER BY nombre_completo"
                )
                return cursor.fetchall()
        finally:
            conexion.close()