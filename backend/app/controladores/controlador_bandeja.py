import math

from app.persistencia.bandeja_dao import BandejaDao

POR_PAGINA = 15


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorBandeja:

    def __init__(self):
        self.bandeja_dao = BandejaDao()

    def listar(self, id_usuario, pagina):
        total, _, _ = self.bandeja_dao.listar(id_usuario, 0, 0)
        paginas = max(1, math.ceil(total / POR_PAGINA))
        pagina = min(pagina, paginas)
        total, no_leidas, filas = self.bandeja_dao.listar(id_usuario, POR_PAGINA, (pagina - 1) * POR_PAGINA)
        return {
            "no_leidas": no_leidas,
            "total": total,
            "pagina": pagina,
            "paginas": paginas,
            "por_pagina": POR_PAGINA,
            "notificaciones": [{
                "id_notificacion": n["id_notificacion"],
                "titulo": n["titulo"],
                "mensaje": n["mensaje"],
                "fecha_hora": n["fecha_hora"],
                "leida": bool(n["leida"]),
                "tipo": n["tipo"],
                "destino": n["destino"],
            } for n in filas],
        }

    def no_leidas(self, id_usuario):
        return {"no_leidas": self.bandeja_dao.no_leidas(id_usuario)}

    def marcar_leida(self, id_usuario, id_notificacion):
        if not self.bandeja_dao.marcar_leida(id_usuario, id_notificacion):
            raise ErrorCasoDeUso("notificacion", "La notificación no existe")
        return self.no_leidas(id_usuario)

    def marcar_todas(self, id_usuario):
        self.bandeja_dao.marcar_todas(id_usuario)
        return self.no_leidas(id_usuario)