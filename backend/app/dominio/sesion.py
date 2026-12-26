import secrets
from datetime import datetime, timedelta, timezone

import jwt

from app import config


class Sesion:

    def __init__(self, id_usuario, rol, fecha_hora_acceso, expiracion_sesion, token_sesion=None, id_sesion=None):
        self.id_usuario = id_usuario
        self.rol = rol
        self.fecha_hora_acceso = fecha_hora_acceso
        self.expiracion_sesion = expiracion_sesion
        self.token_sesion = token_sesion
        self.id_sesion = id_sesion

    @classmethod
    def create(cls, id_usuario, rol):
        ahora = datetime.now(timezone.utc)
        return cls(id_usuario, rol, ahora, ahora + timedelta(hours=config.SESION_HORAS), id_sesion=secrets.token_hex(16))

    def generar_token(self):
        if not config.SESION_CLAVE:
            raise RuntimeError("Falta SESION_CLAVE en el archivo .env")
        datos = {
            "sub": str(self.id_usuario),
            "rol": self.rol,
            "iat": self.fecha_hora_acceso,
            "exp": self.expiracion_sesion,
        }
        if self.id_sesion:
            datos["sid"] = self.id_sesion
        self.token_sesion = jwt.encode(datos, config.SESION_CLAVE, algorithm="HS256")
        return self.token_sesion

    @classmethod
    def desde_token(cls, token):
        try:
            datos = jwt.decode(token, config.SESION_CLAVE, algorithms=["HS256"])
        except jwt.InvalidTokenError:
            return None
        return cls(
            int(datos["sub"]),
            datos["rol"],
            datetime.fromtimestamp(datos["iat"], timezone.utc),
            datetime.fromtimestamp(datos["exp"], timezone.utc),
            token,
            datos.get("sid"),
        )