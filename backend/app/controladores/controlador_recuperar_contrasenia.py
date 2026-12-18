import secrets
from datetime import datetime, timedelta

from app import config
from app.persistencia.usuario_dao import UsuarioDao
from app.servicios_externos.servicio_correo import ErrorCorreo, ServicioCorreo

MINUTOS_VALIDEZ_ENLACE = 30
ESTADOS_SIN_RECUPERACION = ("Eliminado", "Pendiente de verificación")


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorRecuperarContrasenia:

    def __init__(self):
        self.usuario_dao = UsuarioDao()
        self.servicio_correo = ServicioCorreo()

    def solicitar_enlace(self, mail):
        mail = mail.strip().lower()
        u = self.usuario_dao.get_by_mail(mail)
        if u is not None and u["estado_usuario"] not in ESTADOS_SIN_RECUPERACION:
            token = secrets.token_urlsafe(32)
            vencimiento = datetime.now() + timedelta(minutes=MINUTOS_VALIDEZ_ENLACE)
            enlace = f"{config.APP_URL}/?recuperar={token}"
            try:
                self.servicio_correo.enviar_recuperacion(mail, u["nombre_completo"], enlace)
            except ErrorCorreo:
                raise ErrorCasoDeUso("correo", "No pudimos enviar el correo. Probá de nuevo más tarde")
            self.usuario_dao.renovar_token(u["id_usuario"], token, vencimiento)
        return {"mail": mail, "mensaje": "El enlace vence en 30 minutos"}

    def verificar_enlace(self, token):
        u = self.usuario_dao.get_by_token(token)
        if (u is None or u["estado_usuario"] in ESTADOS_SIN_RECUPERACION
                or u["vencimiento_token"] is None or u["vencimiento_token"] < datetime.now()):
            raise ErrorCasoDeUso("3.a", "El enlace no es válido", ["Solicitar un enlace nuevo"])
        return u

    def crear_contrasenia(self, token, contrasenia, repeticion):
        u = self.verificar_enlace(token)
        faltantes = self.requisitos_faltantes(contrasenia)
        if faltantes:
            raise ErrorCasoDeUso("4.a", "La contraseña no cumple los requisitos", faltantes)
        if contrasenia != repeticion:
            raise ErrorCasoDeUso("4.b", "Las contraseñas no coinciden")
        self.usuario_dao.actualizar_contrasenia(u["id_usuario"], contrasenia)
        return {"mensaje": "Tu contraseña fue actualizada"}

    def requisitos_faltantes(self, contrasenia):
        faltantes = []
        if len(contrasenia) < 8:
            faltantes.append("Al menos 8 caracteres")
        if not any(c.isupper() for c in contrasenia):
            faltantes.append("Una letra mayúscula")
        if not any(c.isdigit() for c in contrasenia):
            faltantes.append("Un número")
        return faltantes