import hashlib
import secrets
from datetime import datetime, timezone

from app.dispositivos import describir, ocultar_ip
from app.persistencia.sesiones_abiertas_dao import SesionesAbiertasDao


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


def clave_de(id_sesion):
    return hashlib.sha256(id_sesion.encode("utf-8")).hexdigest() if id_sesion else None


def ahora_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


def sin_zona(fecha):
    return fecha.astimezone(timezone.utc).replace(tzinfo=None) if fecha.tzinfo else fecha


def iso(fecha):
    return fecha.strftime("%Y-%m-%dT%H:%M:%SZ")


class ControladorSesionesAbiertas:

    def __init__(self):
        self.dao = SesionesAbiertasDao()

    def validar(self, ses, user_agent, ip):
        return self.dao.validar(ses.id_usuario, sin_zona(ses.fecha_hora_acceso), clave_de(ses.id_sesion),
                                sin_zona(ses.expiracion_sesion), describir(user_agent), ocultar_ip(ip), ahora_utc())

    def listar(self, ses):
        actual = clave_de(ses.id_sesion)
        sesiones = [
            {"id_sesion": s["id_sesion"], "dispositivo": s["descripcion"], "ip": s["ip"], "inicio": iso(s["inicio"]),
             "ultimo_uso": iso(s["ultimo_uso"]), "actual": s["clave"] == actual}
            for s in self.dao.listar(ses.id_usuario, ahora_utc())
        ]
        sesiones.sort(key=lambda s: not s["actual"])
        return {"sesiones": sesiones, "otras": sum(1 for s in sesiones if not s["actual"])}

    def cerrar(self, ses, id_sesion):
        actual = next((s for s in self.listar(ses)["sesiones"] if s["actual"]), None)
        if actual and actual["id_sesion"] == id_sesion:
            raise ErrorCasoDeUso("actual", "Para cerrar esta sesión usá “Cerrar sesión”")
        if not self.dao.cerrar(ses.id_usuario, id_sesion, ahora_utc()):
            raise ErrorCasoDeUso("sesion_inexistente", "Esa sesión ya no está abierta")
        return {"mensaje": "Sesión cerrada", **self.listar(ses)}

    def cerrar_otras(self, ses):
        if not ses.id_sesion:
            raise ErrorCasoDeUso("sesion_antigua", "Volvé a iniciar sesión para poder cerrar las demás")
        cerradas = self.dao.cerrar_otras(ses.id_usuario, clave_de(ses.id_sesion), clave_de(secrets.token_hex(16)), ahora_utc())
        return {"mensaje": f"Se cerraron {cerradas} {'sesión' if cerradas == 1 else 'sesiones'}", "cerradas": cerradas, **self.listar(ses)}

    def cerrar_actual(self, ses):
        if ses.id_sesion:
            self.dao.cerrar_por_clave(clave_de(ses.id_sesion), ahora_utc())
        return {"mensaje": "Sesión cerrada"}