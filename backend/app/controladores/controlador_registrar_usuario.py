import re
import secrets
from datetime import datetime, timedelta

from app import config
from app.persistencia.usuario_dao import UsuarioDao
from app.servicios_externos.servicio_correo import ErrorCorreo, ServicioCorreo

FORMATO_MAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
HORAS_VALIDEZ_ENLACE = 24


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorRegistrarUsuario:

    def __init__(self):
        self.usuario_dao = UsuarioDao()
        self.servicio_correo = ServicioCorreo()

    def registrar_usuario(self, nombre_completo, mail, contrasenia, acepta_terminos, rol="Viajero", telefono=None):
        nombre_completo = " ".join(nombre_completo.split())
        mail = mail.strip().lower()

        if not FORMATO_MAIL.match(mail):
            raise ErrorCasoDeUso("1.a", "Formato de correo inválido")
        if not self.validar_contrasenia(contrasenia):
            raise ErrorCasoDeUso("1.a", "La contraseña no cumple los requisitos")
        if not acepta_terminos:
            raise ErrorCasoDeUso("1.c", "Debe aceptar los Términos y Condiciones")
        if self.usuario_dao.existe_mail(mail):
            raise ErrorCasoDeUso("1.b", "Correo ya vinculado a una cuenta existente", ["Recuperar contraseña"])

        token, vencimiento = self.generar_token()
        self.enviar_correo(mail, nombre_completo, token)
        self.usuario_dao.save(nombre_completo, mail, contrasenia, rol, telefono, token, vencimiento, datetime.now())

        return {"mensaje": "Te enviamos un correo para verificar tu cuenta", "mail": mail}

    def verificar_cuenta(self, token):
        u = self.usuario_dao.get_by_token(token)
        if u is None or u["estado_usuario"] != "Pendiente de verificación":
            raise ErrorCasoDeUso("enlace", "El enlace no es válido")

        if u["vencimiento_token"] < datetime.now():
            nuevo_token, vencimiento = self.generar_token()
            self.enviar_correo(u["mail"], u["nombre_completo"], nuevo_token)
            self.usuario_dao.renovar_token(u["id_usuario"], nuevo_token, vencimiento)
            raise ErrorCasoDeUso("4.a", "El enlace venció. Te enviamos un nuevo correo de verificación")

        self.usuario_dao.activar(u["id_usuario"])
        pantalla = "registrar_comercio" if u["rol"] == "Comercio" else "preferencias"
        return {"mensaje": "Cuenta verificada", "pantalla": pantalla}

    def validar_contrasenia(self, contrasenia):
        return (
            len(contrasenia) >= 8
            and any(c.isupper() for c in contrasenia)
            and any(c.isdigit() for c in contrasenia)
        )

    def generar_token(self):
        return secrets.token_urlsafe(32), datetime.now() + timedelta(hours=HORAS_VALIDEZ_ENLACE)

    def enviar_correo(self, mail, nombre, token):
        enlace = f"{config.APP_URL}/?verificar={token}"
        try:
            self.servicio_correo.enviar_verificacion(mail, nombre, enlace)
        except ErrorCorreo:
            raise ErrorCasoDeUso("correo", "No pudimos enviar el correo de verificación. Probá de nuevo más tarde")