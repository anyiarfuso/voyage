from app.persistencia.conexion import obtener_conexion
from app.persistencia.notificador import notificar


class CancelarViajeDao:

    def cancelar(self, id_itinerario, id_creador, ahora):
        conexion = obtener_conexion()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT estado, fecha_fin, id_usuario_creador FROM ITINERARIOS WHERE id_itinerario = %s FOR UPDATE",
                    (id_itinerario,),
                )
                itinerario = cursor.fetchone()
                if itinerario is None or itinerario["id_usuario_creador"] != id_creador:
                    conexion.rollback()
                    return None
                if itinerario["estado"] == "Cancelado" or itinerario["fecha_fin"] < ahora.date():
                    conexion.rollback()
                    return None
                cursor.execute("UPDATE ITINERARIOS SET estado = 'Cancelado' WHERE id_itinerario = %s", (id_itinerario,))
                cursor.execute(
                    "SELECT g.id_grupo, g.nombre_grupo, u.nombre_completo FROM GRUPO_VIAJE g "
                    "JOIN USUARIOS u ON u.id_usuario = %s WHERE g.id_itinerario = %s",
                    (id_creador, id_itinerario),
                )
                grupo = cursor.fetchone()
                notificados = 0
                if grupo is not None:
                    cursor.execute(
                        "SELECT id_usuario FROM GRUPOS_USUARIO WHERE id_grupo = %s AND id_usuario <> %s",
                        (grupo["id_grupo"], id_creador),
                    )
                    mensaje = f"{grupo['nombre_completo']} canceló el viaje {grupo['nombre_grupo']}"
                    for integrante in cursor.fetchall():
                        if notificar(cursor, integrante["id_usuario"], "Cambios en el itinerario", "Viajero",
                                     "Viaje cancelado", mensaje, ahora, f"itinerario:{id_itinerario}"):
                            notificados += 1
            conexion.commit()
            return notificados
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()