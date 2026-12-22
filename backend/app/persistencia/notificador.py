def notificar(cursor, id_usuario, tipo, destinatario, titulo, mensaje, fecha, destino=None, una_vez=False, sin_repetir_desde=None):
    cursor.execute(
        "SELECT id_tipo FROM TIPOS_NOTIFICACION WHERE nombre = %s AND destinatario = %s",
        (tipo, destinatario),
    )
    fila = cursor.fetchone()
    if fila is None:
        return False
    id_tipo = fila["id_tipo"]
    cursor.execute(
        "SELECT COALESCE(c.activa, TRUE) AS activa FROM USUARIOS u "
        "LEFT JOIN CONFIG_NOTIF c ON c.id_usuario = u.id_usuario AND c.id_tipo = %s "
        "WHERE u.id_usuario = %s AND u.estado_usuario = 'Activo'",
        (id_tipo, id_usuario),
    )
    usuario = cursor.fetchone()
    if usuario is None or not usuario["activa"]:
        return False
    if una_vez:
        cursor.execute(
            "SELECT 1 FROM NOTIFICACIONES WHERE id_usuario = %s AND id_tipo = %s AND destino = %s LIMIT 1",
            (id_usuario, id_tipo, destino),
        )
        if cursor.fetchone():
            return False
    if sin_repetir_desde is not None:
        cursor.execute(
            "SELECT 1 FROM NOTIFICACIONES WHERE id_usuario = %s AND id_tipo = %s AND fecha_hora >= %s LIMIT 1",
            (id_usuario, id_tipo, sin_repetir_desde),
        )
        if cursor.fetchone():
            return False
    cursor.execute(
        "INSERT INTO NOTIFICACIONES (titulo, mensaje, fecha_hora, leida, id_usuario, id_tipo, destino) "
        "VALUES (%s, %s, %s, FALSE, %s, %s, %s)",
        (titulo, mensaje, fecha, id_usuario, id_tipo, destino),
    )
    return True