import pymysql

from app.persistencia.conexion import obtener_conexion

LOTE = 200


class RespaldoDao:

    def volcar(self, escribir):
        conexion = obtener_conexion()
        try:
            with conexion.cursor(pymysql.cursors.Cursor) as cursor:
                cursor.execute("START TRANSACTION WITH CONSISTENT SNAPSHOT")
                cursor.execute("SHOW FULL TABLES WHERE Table_type = 'BASE TABLE'")
                tablas = sorted(fila[0] for fila in cursor.fetchall())
                filas_totales = 0
                for tabla in tablas:
                    cursor.execute(f"SHOW CREATE TABLE `{tabla}`")
                    creacion = cursor.fetchone()[1].replace("CREATE TABLE", "CREATE TABLE IF NOT EXISTS", 1)
                    escribir(f"\n{creacion};\n")
                    cursor.execute(f"SELECT * FROM `{tabla}`")
                    columnas = ", ".join(f"`{d[0]}`" for d in cursor.description)
                    while True:
                        filas = cursor.fetchmany(LOTE)
                        if not filas:
                            break
                        valores = ",\n".join("(" + ", ".join(conexion.escape(v) for v in fila) + ")" for fila in filas)
                        escribir(f"INSERT INTO `{tabla}` ({columnas}) VALUES\n{valores};\n")
                        filas_totales += len(filas)
                conexion.rollback()
                return len(tablas), filas_totales
        finally:
            conexion.close()