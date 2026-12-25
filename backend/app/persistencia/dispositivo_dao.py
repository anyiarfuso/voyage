from datetime import datetime, timedelta, timezone

from app.persistencia.conexion import obtener_conexion


class DispositivoDao:

    def registrar_acceso(self, id_usuario, huella, descripcion, ip, ahora, token_hash, vencimiento):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT id_usuario FROM USUARIOS WHERE id_usuario = %s FOR UPDATE", (id_usuario,))
                cursor.execute(
                    "SELECT id_dispositivo, estado FROM DISPOSITIVOS_CONOCIDOS WHERE id_usuario = %s AND huella = %s",
                    (id_usuario, huella),
                )
                existente = cursor.fetchone()
                if existente and existente["estado"] == "Confiable":
                    cursor.execute(
                        "UPDATE DISPOSITIVOS_CONOCIDOS SET ultima_vez = %s, ip = %s WHERE id_dispositivo = %s",
                        (ahora, ip, existente["id_dispositivo"]),
                    )
                    conexion.commit()
                    return "conocido"
                cursor.execute("SELECT COUNT(*) AS n FROM DISPOSITIVOS_CONOCIDOS WHERE id_usuario = %s", (id_usuario,))
                primero = cursor.fetchone()["n"] == 0
                if existente:
                    cursor.execute(
                        "UPDATE DISPOSITIVOS_CONOCIDOS SET estado = 'Confiable', ultima_vez = %s, ip = %s, "
                        "token_alerta = %s, vencimiento_alerta = %s WHERE id_dispositivo = %s",
                        (ahora, ip, token_hash, vencimiento, existente["id_dispositivo"]),
                    )
                else:
                    cursor.execute(
                        "INSERT INTO DISPOSITIVOS_CONOCIDOS (id_usuario, huella, descripcion, ip, primera_vez, ultima_vez, "
                        "token_alerta, vencimiento_alerta) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                        (id_usuario, huella, descripcion, ip, ahora, ahora,
                         None if primero else token_hash, None if primero else vencimiento),
                    )
            conexion.commit()
            return "primero" if primero else "nuevo"
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def bloquear_por_token(self, token_hash, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT id_dispositivo, id_usuario FROM DISPOSITIVOS_CONOCIDOS "
                    "WHERE token_alerta = %s AND vencimiento_alerta >= %s FOR UPDATE",
                    (token_hash, ahora),
                )
                dispositivo = cursor.fetchone()
                if dispositivo is None:
                    conexion.rollback()
                    return None
                cursor.execute(
                    "UPDATE DISPOSITIVOS_CONOCIDOS SET estado = 'Bloqueado', token_alerta = NULL, vencimiento_alerta = NULL "
                    "WHERE id_dispositivo = %s",
                    (dispositivo["id_dispositivo"],),
                )
                cursor.execute(
                    "UPDATE USUARIOS SET sesiones_desde = %s WHERE id_usuario = %s",
                    ((datetime.now(timezone.utc) + timedelta(seconds=1)).replace(microsecond=0, tzinfo=None), dispositivo["id_usuario"]),
                )
            conexion.commit()
            return dispositivo["id_usuario"]
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()