import smtplib
from email.message import EmailMessage

from app import config


class ErrorCorreo(Exception):
    pass


class ServicioCorreo:

    def enviar_verificacion(self, mail, nombre, enlace):
        cuerpo = (
            f"Hola {nombre}:\n\n"
            "Para activar tu cuenta de Voyage, abrí este enlace:\n"
            f"{enlace}\n\n"
            "El enlace vence en 24 horas.\n"
        )
        self.enviar(mail, "Verificá tu cuenta de Voyage", cuerpo)
    def enviar_recuperacion(self, mail, nombre, enlace):
        cuerpo = (
            f"Hola {nombre}:\n\n"
            "Para crear una contraseña nueva, abrí este enlace:\n"
            f"{enlace}\n\n"
            "El enlace vence en 30 minutos y se puede usar una sola vez.\n"
            "Si no pediste cambiar tu contraseña, ignorá este correo.\n"
        )
        self.enviar(mail, "Creá una contraseña nueva en Voyage", cuerpo)
    def enviar_aviso_cambio_correo(self, mail_anterior, nombre, mail_nuevo):
        cuerpo = (
            f"Hola {nombre}:\n\n"
            "El correo de tu cuenta fue modificado.\n"
            f"A partir de ahora vas a iniciar sesión con {mail_nuevo}.\n\n"
            "Si no hiciste este cambio, escribinos a soporte.\n"
        )
        self.enviar(mail_anterior, "El correo de tu cuenta fue modificado", cuerpo)
    def enviar_confirmacion_eliminacion(self, mail, nombre):
        cuerpo = (
            f"Hola {nombre}:\n\n"
            "Tu cuenta de Voyage fue eliminada.\n"
            "Borramos tus datos personales. Tu participación en viajes grupales quedó como Usuario eliminado.\n"
        )
        self.enviar(mail, "Tu cuenta de Voyage fue eliminada", cuerpo)
    
    def enviar_resultado_alta(self, mail, nombre, razon_social, resultado, motivo=None):
        if resultado == "Aprobada":
            cuerpo = (
                f"Hola {nombre}:\n\n"
                f"Aprobamos el alta de {razon_social} como comercio aliado de Voyage.\n"
                "Tu suscripción comercial ya está activa.\n"
            )
        else:
            cuerpo = (
                f"Hola {nombre}:\n\n"
                f"Rechazamos el alta de {razon_social} como comercio aliado de Voyage.\n"
                f"Motivo: {motivo}\n\n"
                "Te reintegramos el importe abonado por Mercado Pago.\n"
            )
        self.enviar(mail, f"Tu solicitud de alta fue {resultado.lower()}", cuerpo)

    def enviar_resumen_diario(self, mail, nombre, resumen):
        cuerpo = (
            f"Hola {nombre}:\n\n"
            f"{resumen}\n\n"
            "Podés revisarlos desde el panel de administración de Voyage.\n"
        )
        self.enviar(mail, "Resumen diario de Voyage", cuerpo)
    def enviar_alerta_inicio(self, mail, nombre, dispositivo, ip, cuando, enlace):
        cuerpo = (
            f"Hola {nombre}:\n\n"
            "Alguien inició sesión en tu cuenta de Voyage desde un dispositivo nuevo:\n\n"
            f"Dispositivo: {dispositivo}\n"
            f"IP aproximada: {ip}\n"
            f"Fecha: {cuando}\n\n"
            "Si fuiste vos, no tenés que hacer nada.\n\n"
            "Si no fuiste vos, abrí este enlace para cerrar todas las sesiones de tu cuenta:\n"
            f"{enlace}\n\n"
            "Después te recomendamos crear una contraseña nueva. El enlace vence en 7 días.\n"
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
        mensaje.set_content(cuerpo)
        try:
            with smtplib.SMTP(config.SMTP_SERVIDOR, config.SMTP_PUERTO, timeout=20) as servidor:
                servidor.starttls()
                servidor.login(config.SMTP_USUARIO, config.SMTP_CONTRASENIA)
                servidor.send_message(mensaje)
        except (smtplib.SMTPException, OSError) as e:
            raise ErrorCorreo(str(e))