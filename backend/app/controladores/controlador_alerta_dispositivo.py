import secrets
from datetime import datetime, timedelta

from app import config, dispositivos
from app.persistencia.dispositivo_dao import DispositivoDao
from app.servicios_externos.servicio_correo import ServicioCorreo

VALIDEZ_ENLACE = timedelta(days=7)


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


class ControladorAlertaDispositivo:

    def __init__(self):
        self.dao = DispositivoDao()
        self.correo = ServicioCorreo()

    def revisar_acceso(self, id_usuario, mail, nombre, user_agent, ip, ahora=None):
        ahora = ahora or datetime.now()
        descripcion = dispositivos.describir(user_agent)
        token = secrets.token_urlsafe(32)
        resultado = self.dao.registrar_acceso(id_usuario, dispositivos.huella(descripcion), descripcion, ip, ahora,
                                              dispositivos.hash_token(token), ahora + VALIDEZ_ENLACE)
        if resultado == "nuevo":
            try:
                self.correo.enviar_alerta_inicio(
                    mail, nombre, descripcion, dispositivos.ocultar_ip(ip),
                    ahora.strftime("%d/%m/%Y %H:%M"), f"{config.APP_URL}/?no_fui_yo={token}",
                )
            except Exception:
                pass
        return resultado

    def no_fui_yo(self, token):
        if not token or len(token) > 100:
            raise ErrorCasoDeUso("enlace", "El enlace no es válido o ya venció")
        if self.dao.bloquear_por_token(dispositivos.hash_token(token), datetime.now()) is None:
            raise ErrorCasoDeUso("enlace", "El enlace no es válido o ya venció")
        return {
            "mensaje": "Cerramos todas las sesiones de tu cuenta",
            "recomendacion": "Por seguridad, creá una contraseña nueva",
        }