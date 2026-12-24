import math
import re
import time
from app import config
from app.controladores.controlador_alerta_dispositivo import ControladorAlertaDispositivo
from app.dominio.sesion import Sesion
from app.persistencia.usuario_dao import UsuarioDao

FORMATO_MAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MAX_INTENTOS = 5
VENTANA_SEGUNDOS = 15 * 60
intentos_fallidos = {}

PANTALLA_POR_ROL = {
    "Viajero": "planificacion",
    "Comercio": "validacion_codigos",
    "Administrador": "panel_administracion",
}


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None, datos=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones
        self.datos = datos or {}


class ControladorIniciarSesion:

    def __init__(self):
        self.usuario_dao = UsuarioDao()
        self.alerta = ControladorAlertaDispositivo()
    def iniciar_sesion(self, mail, contrasenia, ip, user_agent=""):
        clave = ((mail or "").strip().lower(), ip)
        self.verificar_intentos(clave)

        if not self.validar_formato(mail, contrasenia):
            self.registrar_fallo(clave)
            raise ErrorCasoDeUso("1.a", "Correo o contraseña incorrectos")

        u = self.usuario_dao.get_by_credenciales(mail.strip().lower(), contrasenia)
        if u is None or u.get_estado() == "Eliminado":
            self.registrar_fallo(clave)
            raise ErrorCasoDeUso("1.a", "Correo o contraseña incorrectos")

        intentos_fallidos.pop(clave, None)

        estado = u.get_estado()
        if estado == "Pendiente de verificación":
            raise ErrorCasoDeUso("1.b", "Cuenta pendiente de verificación",
                                 ["Reenviar correo de verificación"])
        if estado == "Suspendido":
            raise ErrorCasoDeUso("1.c", "Cuenta suspendida",
                                 datos={"contacto_soporte": config.CONTACTO_SOPORTE})
        if estado != "Activo":
            raise ErrorCasoDeUso("1.a", "Correo o contraseña incorrectos")

        ses = Sesion.create(u.id_usuario, u.get_rol())
        token = ses.generar_token()
        acceso = self.alerta.revisar_acceso(u.id_usuario, mail.strip().lower(), u.nombre_completo, user_agent, ip)

        respuesta = {
            "id_usuario": ses.id_usuario,
            "rol": ses.rol,
            "token_sesion": token,
            "fecha_hora_acceso": ses.fecha_hora_acceso,
            "expiracion_sesion": ses.expiracion_sesion,
            "pantalla": PANTALLA_POR_ROL[ses.rol],
            "dispositivo_nuevo": acceso == "nuevo",
        }
        if ses.rol == "Viajero":
            preferencias = self.usuario_dao.get_preferencias(u.id_usuario)
            if len(preferencias) == 0:
                respuesta["pantalla"] = "preferencias"
            else:
                respuesta["perfil_usuario"] = {
                    "itinerarios": self.usuario_dao.get_itinerarios(u.id_usuario),
                    "preferencias": preferencias,
                }
        elif ses.rol == "Comercio" and not self.usuario_dao.tiene_comercio_aliado(u.id_usuario):
            respuesta["pantalla"] = "registrar_comercio"

        return respuesta
    def verificar_intentos(self, clave):
        ahora = time.time()
        recientes = [t for t in intentos_fallidos.get(clave, []) if ahora - t < VENTANA_SEGUNDOS]
        if recientes:
            intentos_fallidos[clave] = recientes
        else:
            intentos_fallidos.pop(clave, None)
        if len(recientes) >= MAX_INTENTOS:
            minutos = math.ceil((VENTANA_SEGUNDOS - (ahora - recientes[0])) / 60)
            raise ErrorCasoDeUso("1.d", f"Demasiados intentos. Probá de nuevo en {minutos} minutos")

    def registrar_fallo(self, clave):
        intentos_fallidos.setdefault(clave, []).append(time.time())
    def validar_formato(self, mail, contrasenia):
        return bool(mail) and bool(contrasenia) and FORMATO_MAIL.match(mail.strip()) is not None