import pymysql

from app.persistencia.conexion import obtener_conexion

CONSULTAS = {
    "personales": (
        "SELECT nombre_completo, mail, dni, edad, sexo, telefono, telefono_emergencia, direccion, "
        "IF(foto_perfil IS NULL, 'No', 'Sí') AS foto_perfil, rol, estado_usuario, fecha_aceptacion_terminos "
        "FROM USUARIOS WHERE id_usuario = %(u)s"
    ),
    "preferencias": (
        "SELECT p.tipo_preferencia, p.preferencia, p.valor, c.nombre_categoria FROM PREFERENCIAS_USUARIO p "
        "LEFT JOIN CATEGORIAS c ON c.id_categoria = p.id_categoria WHERE p.id_usuario = %(u)s "
        "ORDER BY p.tipo_preferencia, p.preferencia"
    ),
    "suscripciones": (
        "SELECT pl.nombre AS plan, s.fecha_inicio, s.fecha_vencimiento, s.estado_suscripcion FROM SUSCRIPCIONES s "
        "JOIN PLANES pl ON pl.id_plan = s.id_plan WHERE s.id_usuario = %(u)s ORDER BY s.fecha_inicio"
    ),
    "pagos": (
        "SELECT pl.nombre AS plan, ps.nro_pago, ps.fecha_pago, ps.precio, ps.estado_pago FROM PAGO_SUSCRIPCION ps "
        "JOIN SUSCRIPCIONES s ON s.id_suscripcion = ps.id_suscripcion JOIN PLANES pl ON pl.id_plan = s.id_plan "
        "WHERE s.id_usuario = %(u)s ORDER BY ps.fecha_pago"
    ),
    "viajes": (
        "SELECT DISTINCT i.id_itinerario, c.nombre_ciudad, c.pais, i.fecha_inicio, i.fecha_fin, i.presupuesto_maximo, i.estado, "
        "IF(i.id_usuario_creador = %(u)s, 'Sí', 'No') AS lo_creaste, g.nombre_grupo FROM ITINERARIOS i "
        "JOIN CIUDADES c ON c.id_ciudad = i.id_ciudad "
        "LEFT JOIN GRUPO_VIAJE g ON g.id_itinerario = i.id_itinerario "
        "LEFT JOIN GRUPOS_USUARIO gu ON gu.id_grupo = g.id_grupo AND gu.id_usuario = %(u)s "
        "WHERE i.id_usuario_creador = %(u)s OR gu.id_usuario IS NOT NULL ORDER BY i.fecha_inicio"
    ),
    "actividades": (
        "SELECT da.id_itinerario, da.fecha, da.hora_inicio_prevista, da.hora_fin_prevista, p.nombre AS lugar, da.estado "
        "FROM DIA_ACT da JOIN ACTIVIDADES a ON a.id_actividad = da.id_actividad JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
        "WHERE da.id_itinerario IN (SELECT i.id_itinerario FROM ITINERARIOS i LEFT JOIN GRUPO_VIAJE g ON g.id_itinerario = i.id_itinerario "
        "LEFT JOIN GRUPOS_USUARIO gu ON gu.id_grupo = g.id_grupo AND gu.id_usuario = %(u)s "
        "WHERE i.id_usuario_creador = %(u)s OR gu.id_usuario IS NOT NULL) "
        "ORDER BY da.id_itinerario, da.fecha, da.orden_secuencia"
    ),
    "votos": (
        "SELECT v.fecha_voto, p.nombre AS lugar, v.valor_voto, v.comentario FROM VOTO_ACTIVIDAD v "
        "JOIN ACTIVIDADES a ON a.id_actividad = v.id_actividad JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
        "WHERE v.id_usuario = %(u)s ORDER BY v.fecha_voto"
    ),
    "encuestas": (
        "SELECT e.fecha, e.id_itinerario, e.estrellas, e.tiempos, e.recomendacion, e.aspectos, e.comentario FROM ENCUESTAS e "
        "WHERE e.id_usuario = %(u)s ORDER BY e.fecha"
    ),
    "gastos": (
        "SELECT g.fecha, gr.nombre_grupo, g.descripcion, g.categoria_gasto, g.monto, "
        "IF(g.id_usuario_pagador = %(u)s, 'Sí', 'No') AS lo_pagaste, gp.monto_asignado AS tu_parte, g.estado FROM GASTOS g "
        "JOIN GRUPO_VIAJE gr ON gr.id_grupo = g.id_grupo "
        "LEFT JOIN GASTO_PARTICIPANTE gp ON gp.id_gasto = g.id_gasto AND gp.id_usuario = %(u)s "
        "WHERE g.id_usuario_pagador = %(u)s OR gp.id_usuario IS NOT NULL ORDER BY g.fecha"
    ),
    "liquidaciones": (
        "SELECT l.fecha_pago, gr.nombre_grupo, l.monto, IF(l.id_usuario_deudor = %(u)s, 'Pagaste', 'Te pagaron') AS sentido, "
        "IF(l.id_usuario_deudor = %(u)s, a.nombre_completo, d.nombre_completo) AS con_quien, l.estado FROM LIQUIDACIONES l "
        "JOIN GRUPO_VIAJE gr ON gr.id_grupo = l.id_grupo JOIN USUARIOS d ON d.id_usuario = l.id_usuario_deudor "
        "JOIN USUARIOS a ON a.id_usuario = l.id_usuario_acreedor "
        "WHERE l.id_usuario_deudor = %(u)s OR l.id_usuario_acreedor = %(u)s ORDER BY l.fecha_pago"
    ),
    "canjes": (
        "SELECT k.fecha, c.razon_social, p.titulo_promo, k.codigo_temporal, k.estado_canje FROM CANJES k "
        "JOIN COMERCIOS_ALIADOS c ON c.cuit = k.cuit JOIN PROMOCIONES p ON p.cuit = k.cuit AND p.id_promocion = k.id_promocion "
        "WHERE k.id_usuario = %(u)s ORDER BY k.fecha"
    ),
    "reportes": (
        "SELECT r.fecha, c.razon_social, p.titulo_promo, r.motivo, r.comentario, r.estado FROM REPORTES_PROMOCION r "
        "JOIN COMERCIOS_ALIADOS c ON c.cuit = r.cuit JOIN PROMOCIONES p ON p.cuit = r.cuit AND p.id_promocion = r.id_promocion "
        "WHERE r.id_usuario = %(u)s ORDER BY r.fecha"
    ),
    "solicitudes": (
        "SELECT s.fecha, s.nombre_local, s.direccion, c.nombre_ciudad, s.comentario, s.estado FROM SOLICITUDES_LOCAL s "
        "LEFT JOIN CIUDADES c ON c.id_ciudad = s.id_ciudad WHERE s.id_usuario = %(u)s ORDER BY s.fecha"
    ),
    "consultas": (
        "SELECT fecha, motivo, mensaje, IF(adjunto IS NULL, 'No', 'Sí') AS adjunto, estado FROM CONSULTAS_SOPORTE "
        "WHERE id_usuario = %(u)s ORDER BY fecha"
    ),
    "notificaciones": (
        "SELECT n.fecha_hora, t.nombre AS tipo, n.titulo, n.mensaje, IF(n.leida, 'Sí', 'No') AS leida FROM NOTIFICACIONES n "
        "JOIN TIPOS_NOTIFICACION t ON t.id_tipo = n.id_tipo WHERE n.id_usuario = %(u)s ORDER BY n.fecha_hora"
    ),
    "configuracion": (
        "SELECT t.nombre AS tipo, IF(c.activa, 'Activada', 'Desactivada') AS estado FROM CONFIG_NOTIF c "
        "JOIN TIPOS_NOTIFICACION t ON t.id_tipo = c.id_tipo WHERE c.id_usuario = %(u)s ORDER BY t.nombre"
    ),
    "publicidad": (
        "SELECT i.fecha_hora, a.titulo, i.segundos_vistos, IF(i.completada, 'Sí', 'No') AS completada, IF(i.clic, 'Sí', 'No') AS clic "
        "FROM IMPRESIONES_ANUNCIO i JOIN ANUNCIOS a ON a.id_anuncio = i.id_anuncio WHERE i.id_usuario = %(u)s ORDER BY i.fecha_hora"
    ),
    "dispositivos": (
        "SELECT descripcion, ip, primera_vez, ultima_vez, estado FROM DISPOSITIVOS_CONOCIDOS WHERE id_usuario = %(u)s ORDER BY primera_vez"
    ),
    "sesiones": (
        "SELECT descripcion, ip, inicio, ultimo_uso, cerrada FROM SESIONES_ABIERTAS "
        "WHERE id_usuario = %(u)s AND descripcion <> 'Cierre de las demás sesiones' ORDER BY inicio"
    ),
    "comercios": (
        "SELECT razon_social, cuit, telefono, mail_facturacion, condicion_iva, domicilio_fiscal, estado_solicitud, fecha_aceptacion_contrato "
        "FROM COMERCIOS_ALIADOS WHERE id_usuario_responsable = %(u)s"
    ),
}

TABLA_INEXISTENTE = 1146


class MisDatosDao:

    def recopilar(self, id_usuario):
        conexion = obtener_conexion()
        datos = {}
        try:
            with conexion.cursor() as cursor:
                for clave, consulta in CONSULTAS.items():
                    try:
                        cursor.execute(consulta, {"u": id_usuario})
                        datos[clave] = cursor.fetchall()
                    except pymysql.err.ProgrammingError as e:
                        if e.args[0] != TABLA_INEXISTENTE:
                            raise
                        datos[clave] = []
            return datos
        finally:
            conexion.close()