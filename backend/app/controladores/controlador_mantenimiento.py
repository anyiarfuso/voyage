import re
from datetime import datetime, timedelta

from app.auditoria import anotar
from app.persistencia.mantenimiento_dao import MantenimientoDao

LARGO_MINIMO = 10
MINUTOS_MINIMOS = 10
DIAS_MAXIMOS = 30
DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


def ahora_local():
    return datetime.now().replace(microsecond=0)


def local(fecha):
    return fecha.astimezone().replace(tzinfo=None) if fecha.tzinfo else fecha


def hasta_texto(fecha):
    return f"{DIAS[fecha.weekday()]} {fecha.strftime('%d/%m')} a las {fecha.strftime('%H:%M')}"


def limpiar(texto):
    return re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f\x7f]", " ", texto or "")).strip()


def publico(aviso):
    return {"id_aviso": aviso["id_aviso"], "mensaje": aviso["mensaje"], "hasta": aviso["hasta"].strftime("%Y-%m-%dT%H:%M:%S"),
            "hasta_texto": hasta_texto(aviso["hasta"])}


def estado_de(aviso, ahora):
    if aviso["quitado"] is not None:
        return "Quitado"
    return "Publicado" if aviso["hasta"] > ahora else "Terminado"


class ControladorMantenimiento:

    def __init__(self):
        self.dao = MantenimientoDao()

    def aviso_publico(self):
        aviso = self.dao.vigente(ahora_local())
        return {"aviso": publico(aviso) if aviso else None}

    def estado(self):
        ahora = ahora_local()
        vigente = self.dao.vigente(ahora)
        return {
            "vigente": {**publico(vigente), "creado_por": vigente["creado_por"], "creado": vigente["creado"].strftime("%d/%m/%Y %H:%M")} if vigente else None,
            "historial": [
                {"id_aviso": a["id_aviso"], "mensaje": a["mensaje"], "hasta": a["hasta"].strftime("%d/%m/%Y %H:%M"),
                 "creado": a["creado"].strftime("%d/%m/%Y %H:%M"), "creado_por": a["creado_por"], "quitado_por": a["quitado_por"],
                 "estado": estado_de(a, ahora)}
                for a in self.dao.historial(10)
            ],
            "minimo": (ahora + timedelta(minutes=MINUTOS_MINIMOS)).strftime("%Y-%m-%dT%H:%M"),
            "maximo": (ahora + timedelta(days=DIAS_MAXIMOS)).strftime("%Y-%m-%dT%H:%M"),
        }

    def publicar(self, id_admin, mensaje, hasta, ip):
        mensaje = limpiar(mensaje)
        if len(mensaje) < LARGO_MINIMO:
            raise ErrorCasoDeUso("mensaje", f"Escribí un mensaje de al menos {LARGO_MINIMO} caracteres")
        hasta = local(hasta).replace(second=0, microsecond=0)
        ahora = ahora_local()
        if hasta < ahora + timedelta(minutes=MINUTOS_MINIMOS):
            raise ErrorCasoDeUso("hasta", f"El aviso tiene que durar al menos {MINUTOS_MINIMOS} minutos desde ahora")
        if hasta > ahora + timedelta(days=DIAS_MAXIMOS):
            raise ErrorCasoDeUso("hasta", f"El aviso no puede durar más de {DIAS_MAXIMOS} días")
        if self.dao.publicar(mensaje, hasta, id_admin, ahora) is None:
            raise ErrorCasoDeUso("vigente", "Ya hay un aviso publicado. Quitalo antes de publicar otro")
        anotar(id_admin, "Mantenimiento", f"Publicó el aviso «{mensaje[:120]}» hasta el {hasta.strftime('%d/%m/%Y %H:%M')}", ip)
        return {"mensaje": "Aviso publicado", **self.estado()}

    def quitar(self, id_admin, id_aviso, ip):
        if not self.dao.quitar(id_aviso, id_admin, ahora_local()):
            raise ErrorCasoDeUso("aviso", "Ese aviso ya no está publicado")
        anotar(id_admin, "Mantenimiento", "Quitó el aviso de mantenimiento antes de tiempo", ip)
        return {"mensaje": "Aviso quitado", **self.estado()}