import smtplib
import time
from email.message import EmailMessage
from html import escape

from app import config, monitoreo

BORDO = "#4e1a1c"
FONDO = "#e2d5b5"
TARJETA = "#efe6d2"
BORDE = "#d3c2a0"
TEXTO = "#2a1314"
SUAVE = "#6e5a4c"
CLARO = "#a08e78"
TITULO = "Lora, Georgia, 'Times New Roman', serif"
NORMAL = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"


class ErrorCorreo(Exception):
    pass


class Cuerpo(str):
    html = None


def armar(titulo, nombre, parrafos, boton=None, datos=None, nota=None, aviso=None):
    lineas = [f"Hola {nombre}:", ""]
    for p in parrafos:
        lineas += [p, ""]
    if datos:
        lineas += [f"{etiqueta}: {valor}" for etiqueta, valor in datos] + [""]
    if aviso:
        lineas += list(aviso) + [""]
    if boton:
        lineas += [f"{boton[0]}:", boton[1], ""]
    if nota:
        lineas += [nota, ""]
    cuerpo = Cuerpo("\n".join(lineas))
    cuerpo.html = plantilla(titulo, nombre, parrafos, boton, datos, nota, aviso)
    return cuerpo


def plantilla(titulo, nombre, parrafos, boton, datos, nota, aviso):
    texto = "".join(
        f'<p style="margin:0 0 14px;font-family:{NORMAL};font-size:15px;line-height:23px;color:{TEXTO};">{escape(p)}</p>'
        for p in parrafos
    )
    tabla = ""
    if datos:
        filas = "".join(
            f'<tr><td style="padding:9px 14px;font-family:{NORMAL};font-size:13px;color:{SUAVE};border-top:1px solid {BORDE};width:40%;">{escape(e)}</td>'
            f'<td style="padding:9px 14px;font-family:{NORMAL};font-size:14px;font-weight:bold;color:{TEXTO};border-top:1px solid {BORDE};">{escape(str(v))}</td></tr>'
            for e, v in datos
        )
        tabla = f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:6px 0 20px;background:{FONDO};border-radius:12px;border-collapse:separate;overflow:hidden;">{filas}</table>'
    recuadro = ""
    if aviso:
        recuadro = (
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 20px;"><tr>'
            f'<td style="background:{FONDO};border-left:4px solid {BORDO};border-radius:8px;padding:12px 16px;font-family:{NORMAL};font-size:14px;line-height:21px;color:{TEXTO};">'
            f'<strong>{escape(aviso[0])}</strong>{"<br>" + escape(aviso[1]) if len(aviso) > 1 else ""}</td></tr></table>'
        )
    accion = ""
    if boton:
        enlace = escape(boton[1], quote=True)
        accion = (
            f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin:8px auto 22px;"><tr>'
            f'<td style="background:{BORDO};border-radius:12px;">'
            f'<a href="{enlace}" style="display:inline-block;padding:14px 30px;font-family:{NORMAL};font-size:15px;font-weight:bold;color:{FONDO};text-decoration:none;">{escape(boton[0])}</a>'
            f'</td></tr></table>'
            f'<p style="margin:0 0 18px;font-family:{NORMAL};font-size:12px;line-height:18px;color:{CLARO};text-align:center;">Si el botón no funciona, copiá este enlace en tu navegador:<br>'
            f'<a href="{enlace}" style="color:{SUAVE};word-break:break-all;">{enlace}</a></p>'
        )
    pie = f'<p style="margin:0;font-family:{NORMAL};font-size:13px;line-height:20px;color:{SUAVE};">{escape(nota)}</p>' if nota else ""
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Lora:wght@700&family=Inter:wght@400;700&display=swap" rel="stylesheet">
<title>{escape(titulo)}</title></head>
<body style="margin:0;padding:0;background:{FONDO};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{FONDO};"><tr><td align="center" style="padding:32px 14px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;">
<tr><td style="background:{BORDO};border-radius:20px 20px 0 0;padding:26px 32px;">
<span style="font-family:{TITULO};font-size:28px;font-weight:bold;color:{FONDO};">Voyage</span><br>
<span style="font-family:{NORMAL};font-size:12px;letter-spacing:1px;color:{BORDE};text-transform:uppercase;">Sistema de planificación de viajes</span>
</td></tr>
<tr><td style="background:{TARJETA};border:1px solid {BORDE};border-top:0;border-radius:0 0 20px 20px;padding:32px;">
<h1 style="margin:0 0 18px;font-family:{TITULO};font-size:24px;line-height:30px;color:{TEXTO};">{escape(titulo)}</h1>
<p style="margin:0 0 14px;font-family:{NORMAL};font-size:15px;line-height:23px;color:{TEXTO};">Hola <strong>{escape(nombre)}</strong>:</p>
{texto}{tabla}{recuadro}{accion}{pie}
</td></tr>
<tr><td style="padding:20px 10px;text-align:center;font-family:{NORMAL};font-size:12px;line-height:18px;color:{SUAVE};">
Este correo lo envió Voyage automáticamente, no hace falta responderlo.<br>¿Necesitás ayuda? Escribinos a {escape(config.CONTACTO_SOPORTE)}
</td></tr>
</table></td></tr></table></body></html>"""


class ServicioCorreo:

    def enviar_verificacion(self, mail, nombre, enlace):
        cuerpo = armar(
            "Activá tu cuenta",
            nombre,
            ["¡Gracias por sumarte a Voyage! Para empezar a planificar tus viajes, confirmá tu correo."],
            boton=("Activar mi cuenta", enlace),
            nota="El enlace vence en 24 horas.",
        )
        self.enviar(mail, "Verificá tu cuenta de Voyage", cuerpo)

    def enviar_recuperacion(self, mail, nombre, enlace):
        cuerpo = armar(
            "Creá una contraseña nueva",
            nombre,
            ["Recibimos un pedido para cambiar la contraseña de tu cuenta."],
            boton=("Crear contraseña nueva", enlace),
            nota="El enlace vence en 30 minutos y se puede usar una sola vez. Si no pediste cambiar tu contraseña, ignorá este correo.",
        )
        self.enviar(mail, "Creá una contraseña nueva en Voyage", cuerpo)

    def enviar_aviso_cambio_correo(self, mail_anterior, nombre, mail_nuevo):
        cuerpo = armar(
            "Cambiamos el correo de tu cuenta",
            nombre,
            ["El correo de tu cuenta fue modificado."],
            datos=[("Nuevo correo", mail_nuevo)],
            aviso=("¿No fuiste vos?", "Escribinos a soporte cuanto antes."),
        )
        self.enviar(mail_anterior, "El correo de tu cuenta fue modificado", cuerpo)

    def enviar_confirmacion_eliminacion(self, mail, nombre):
        cuerpo = armar(
            "Eliminamos tu cuenta",
            nombre,
            [
                "Tu cuenta de Voyage fue eliminada.",
                "Borramos tus datos personales. Tu participación en viajes grupales quedó como Usuario eliminado.",
            ],
            nota="Gracias por haber viajado con nosotros.",
        )
        self.enviar(mail, "Tu cuenta de Voyage fue eliminada", cuerpo)

    def enviar_resultado_alta(self, mail, nombre, razon_social, resultado, motivo=None):
        if resultado == "Aprobada":
            cuerpo = armar(
                "¡Bienvenido a Voyage!",
                nombre,
                [
                    f"Aprobamos el alta de {razon_social} como comercio aliado de Voyage.",
                    "Tu suscripción comercial ya está activa: ya podés iniciar sesión y cargar tus promociones.",
                ],
            )
        else:
            cuerpo = armar(
                "Revisamos tu solicitud",
                nombre,
                [f"Rechazamos el alta de {razon_social} como comercio aliado de Voyage."],
                aviso=(f"Motivo: {motivo}",),
                nota="Te reintegramos el importe abonado por Mercado Pago.",
            )
        self.enviar(mail, f"Tu solicitud de alta fue {resultado.lower()}", cuerpo)

    def enviar_resumen_diario(self, mail, nombre, resumen):
        cuerpo = armar(
            "Resumen del día",
            nombre,
            [resumen],
            nota="Podés revisarlos desde el panel de administración de Voyage.",
        )
        self.enviar(mail, "Resumen diario de Voyage", cuerpo)

    def enviar_alerta_inicio(self, mail, nombre, dispositivo, ip, cuando, enlace):
        cuerpo = armar(
            "¿Fuiste vos?",
            nombre,
            ["Alguien inició sesión en tu cuenta de Voyage desde un dispositivo nuevo:"],
            datos=[("Dispositivo", dispositivo), ("IP aproximada", ip), ("Fecha", cuando)],
            aviso=("Si fuiste vos, no tenés que hacer nada.", "Si no fuiste vos, cerrá todas las sesiones de tu cuenta con el botón de abajo."),
            boton=("No fui yo, cerrar sesiones", enlace),
            nota="Después te recomendamos crear una contraseña nueva. El enlace vence en 7 días.",
        )
        self.enviar(mail, "¿Fuiste vos? Nuevo inicio de sesión en Voyage", cuerpo)

    def enviar(self, mail, asunto, cuerpo):
        if not config.SMTP_USUARIO:
            print(f"\n[CORREO SIMULADO] Para: {mail}\nAsunto: {asunto}\n{cuerpo}", flush=True)
            return
        mensaje = EmailMessage()
        mensaje["Subject"] = asunto
        mensaje["From"] = f"Voyage <{config.MAIL_REMITENTE}>"
        mensaje["To"] = mail
        mensaje.set_content(str(cuerpo))
        if getattr(cuerpo, "html", None):
            mensaje.add_alternative(cuerpo.html, subtype="html")
        inicio = time.perf_counter()
        try:
            with smtplib.SMTP(config.SMTP_SERVIDOR, config.SMTP_PUERTO, timeout=20) as servidor:
                servidor.starttls()
                servidor.login(config.SMTP_USUARIO, config.SMTP_CONTRASENIA)
                servidor.send_message(mensaje)
        except (smtplib.SMTPException, OSError) as e:
            monitoreo.registrar("Correo", inicio, False, "No se pudo enviar el correo")
            raise ErrorCorreo(str(e))
        monitoreo.registrar("Correo", inicio, True)