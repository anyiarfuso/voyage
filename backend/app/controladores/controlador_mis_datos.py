import json
import zipfile
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from io import BytesIO

from app.excel import armar_libro
from app.persistencia.mis_datos_dao import MisDatosDao
from app.persistencia.usuario_dao import UsuarioDao

FECHA = "dd/mm/yyyy"
FECHA_HORA = "dd/mm/yyyy hh:mm"
DINERO = '"$" #,##0.00'

SECCIONES = [
    ("personales", "Datos personales", "DatosPersonales", [
        ("nombre_completo", "Nombre completo"), ("mail", "Correo"), ("dni", "DNI"), ("edad", "Edad"), ("sexo", "Sexo"),
        ("telefono", "Teléfono"), ("telefono_emergencia", "Teléfono de emergencia"), ("direccion", "Dirección"),
        ("foto_perfil", "Tiene foto de perfil"), ("rol", "Tipo de cuenta"), ("estado_usuario", "Estado de la cuenta"),
        ("fecha_aceptacion_terminos", "Aceptó los términos el")]),
    ("preferencias", "Preferencias", "Preferencias", [
        ("tipo_preferencia", "Tipo"), ("preferencia", "Preferencia"), ("valor", "Valor"), ("nombre_categoria", "Categoría")]),
    ("suscripciones", "Suscripciones", "Suscripciones", [
        ("plan", "Plan"), ("fecha_inicio", "Desde"), ("fecha_vencimiento", "Hasta"), ("estado_suscripcion", "Estado")]),
    ("pagos", "Pagos", "Pagos", [
        ("plan", "Plan"), ("nro_pago", "Pago número"), ("fecha_pago", "Fecha"), ("precio", "Importe"), ("estado_pago", "Estado")]),
    ("viajes", "Viajes", "Viajes", [
        ("id_itinerario", "Viaje número"), ("nombre_ciudad", "Ciudad"), ("pais", "País"), ("fecha_inicio", "Desde"),
        ("fecha_fin", "Hasta"), ("presupuesto_maximo", "Presupuesto"), ("estado", "Estado"), ("lo_creaste", "Lo creaste vos"),
        ("nombre_grupo", "Grupo")]),
    ("actividades", "Actividades de tus viajes", "Actividades", [
        ("id_itinerario", "Viaje número"), ("fecha", "Fecha"), ("hora_inicio_prevista", "Desde"), ("hora_fin_prevista", "Hasta"),
        ("lugar", "Lugar"), ("estado", "Estado")]),
    ("votos", "Votos", "Votos", [
        ("fecha_voto", "Fecha"), ("lugar", "Actividad"), ("valor_voto", "Voto"), ("comentario", "Comentario")]),
    ("encuestas", "Encuestas", "Encuestas", [
        ("fecha", "Fecha"), ("id_itinerario", "Viaje número"), ("estrellas", "Estrellas"), ("tiempos", "Tiempos"),
        ("recomendacion", "Recomendación"), ("aspectos", "Aspectos"), ("comentario", "Comentario")]),
    ("gastos", "Gastos de grupo", "Gastos", [
        ("fecha", "Fecha"), ("nombre_grupo", "Grupo"), ("descripcion", "Descripción"), ("categoria_gasto", "Categoría"),
        ("monto", "Monto total"), ("lo_pagaste", "Lo pagaste vos"), ("tu_parte", "Tu parte"), ("estado", "Estado")]),
    ("liquidaciones", "Pagos entre integrantes", "Liquidaciones", [
        ("fecha_pago", "Fecha"), ("nombre_grupo", "Grupo"), ("monto", "Monto"), ("sentido", "Movimiento"),
        ("con_quien", "Con quién"), ("estado", "Estado")]),
    ("canjes", "Canjes de promociones", "Canjes", [
        ("fecha", "Fecha"), ("razon_social", "Comercio"), ("titulo_promo", "Promoción"), ("codigo_temporal", "Código"),
        ("estado_canje", "Estado")]),
    ("reportes", "Reportes de promociones", "Reportes", [
        ("fecha", "Fecha"), ("razon_social", "Comercio"), ("titulo_promo", "Promoción"), ("motivo", "Motivo"),
        ("comentario", "Comentario"), ("estado", "Estado")]),
    ("solicitudes", "Locales que pediste agregar", "Solicitudes", [
        ("fecha", "Fecha"), ("nombre_local", "Local"), ("direccion", "Dirección"), ("nombre_ciudad", "Ciudad"),
        ("comentario", "Comentario"), ("estado", "Estado")]),
    ("consultas", "Consultas a soporte", "Consultas", [
        ("fecha", "Fecha"), ("motivo", "Motivo"), ("mensaje", "Mensaje"), ("adjunto", "Tenía adjunto"), ("estado", "Estado")]),
    ("notificaciones", "Notificaciones", "Notificaciones", [
        ("fecha_hora", "Fecha"), ("tipo", "Tipo"), ("titulo", "Título"), ("mensaje", "Mensaje"), ("leida", "Leída")]),
    ("configuracion", "Configuración de notificaciones", "Configuracion", [("tipo", "Tipo"), ("estado", "Estado")]),
    ("publicidad", "Publicidad que viste", "Publicidad", [
        ("fecha_hora", "Fecha"), ("titulo", "Anuncio"), ("segundos_vistos", "Segundos vistos"), ("completada", "Completo"),
        ("clic", "Hiciste clic")]),
    ("dispositivos", "Dispositivos", "Dispositivos", [
        ("descripcion", "Dispositivo"), ("ip", "IP"), ("primera_vez", "Primera vez"), ("ultima_vez", "Última vez"),
        ("estado", "Estado")]),
    ("sesiones", "Sesiones", "Sesiones", [
        ("descripcion", "Dispositivo"), ("ip", "IP"), ("inicio", "Inicio"), ("ultimo_uso", "Último uso"), ("cerrada", "Cerrada el")]),
    ("comercios", "Comercios a tu cargo", "Comercios", [
        ("razon_social", "Razón social"), ("cuit", "CUIT"), ("telefono", "Teléfono"), ("mail_facturacion", "Correo de facturación"),
        ("condicion_iva", "Condición frente al IVA"), ("domicilio_fiscal", "Domicilio fiscal"), ("estado_solicitud", "Estado"),
        ("fecha_aceptacion_contrato", "Aceptó el contrato el")]),
]

LEEME = """MIS DATOS EN VOYAGE
Generado el {generado} para {nombre} ({mail}).

Este archivo tiene todos los datos personales que Voyage guarda sobre vos, como indica la
Ley 25.326 de Protección de los Datos Personales (derecho de acceso, artículo 14).

Qué hay adentro:
  - mis-datos.xlsx: los mismos datos en una planilla, una hoja por tema, para leerlos fácil.
  - mis-datos.json: los mismos datos en un formato que otros programas pueden leer.

Qué no incluye y por qué:
  - Tu contraseña: solo guardamos una versión cifrada que no se puede revertir.
  - Códigos internos de seguridad (enlaces de verificación, identificadores de sesión).
  - Datos de otras personas, salvo el nombre de quien participó con vos en un pago de grupo.

Si algún dato está mal, podés corregirlo desde Perfil > Datos personales.
Si querés que borremos tu cuenta, podés hacerlo desde Perfil > Datos personales > Eliminar cuenta.
Ante cualquier duda, escribinos desde Perfil > Ayuda.

La Agencia de Acceso a la Información Pública es el organismo de control de la Ley 25.326.
"""


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


def para_planilla(valor):
    if isinstance(valor, timedelta):
        minutos = int(valor.total_seconds() // 60)
        return f"{minutos // 60:02d}:{minutos % 60:02d}"
    if isinstance(valor, time):
        return valor.strftime("%H:%M")
    if isinstance(valor, Decimal):
        return float(valor)
    return "" if valor is None else valor


def para_json(valor):
    valor = para_planilla(valor)
    if isinstance(valor, (datetime, date)):
        return valor.isoformat()
    return None if valor == "" else valor


def formato_de(filas, campo):
    muestra = next((f[campo] for f in filas if f[campo] is not None), None)
    if isinstance(muestra, datetime):
        return FECHA_HORA
    if isinstance(muestra, date):
        return FECHA
    if isinstance(muestra, Decimal) and campo in ("precio", "monto", "tu_parte"):
        return DINERO
    return None


class ControladorMisDatos:

    def __init__(self):
        self.dao = MisDatosDao()
        self.usuario_dao = UsuarioDao()

    def exportar(self, id_usuario, contrasenia, ahora=None):
        if not contrasenia or not self.usuario_dao.contrasenia_correcta(id_usuario, contrasenia):
            raise ErrorCasoDeUso("contrasenia", "La contraseña no es correcta")
        ahora = ahora or datetime.now()
        datos = self.dao.recopilar(id_usuario)
        persona = datos["personales"][0]
        generado = ahora.strftime("%d/%m/%Y %H:%M")

        contenido_json = {
            "generado": ahora.isoformat(timespec="seconds"),
            "titular": {"nombre": persona["nombre_completo"], "correo": persona["mail"]},
            "ley": "Ley 25.326 de Protección de los Datos Personales, artículo 14",
        }
        hojas = []
        tarjetas = []
        for clave, titulo, tabla, columnas in SECCIONES:
            filas = datos.get(clave, [])
            contenido_json[clave] = [{encabezado: para_json(f[campo]) for campo, encabezado in columnas} for f in filas]
            hojas.append({
                "titulo": titulo, "tabla": tabla, "encabezados": [e for _, e in columnas],
                "filas": [[para_planilla(f[campo]) for campo, _ in columnas] for f in filas],
                "formatos": {i: formato_de(filas, campo) for i, (campo, _) in enumerate(columnas, start=1) if formato_de(filas, campo)},
                "descripcion": f"{len(filas)} {'registro' if len(filas) == 1 else 'registros'}",
            })
        for clave, nombre in (("viajes", "Viajes"), ("canjes", "Canjes"), ("notificaciones", "Notificaciones")):
            tarjetas.append((nombre, len(datos.get(clave, [])), None, "#,##0"))

        planilla = armar_libro("Mis datos", "Toda tu cuenta", generado, tarjetas, [], datos=hojas, titulo_datos="Qué hay en este archivo",
                               aviso_datos="Una hoja por tema con todos los datos personales que Voyage guarda sobre vos "
                                           "(Ley 25.326, artículo 14). Tocá un tema para ir a su hoja.")
        salida = BytesIO()
        with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as archivo:
            archivo.writestr("LEEME.txt", LEEME.format(generado=generado, nombre=persona["nombre_completo"], mail=persona["mail"]))
            archivo.writestr("mis-datos.xlsx", planilla)
            archivo.writestr("mis-datos.json", json.dumps(contenido_json, ensure_ascii=False, indent=2))
        return salida.getvalue(), f"mis-datos-voyage-{ahora:%Y-%m-%d}.zip"