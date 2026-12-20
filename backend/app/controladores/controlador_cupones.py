import math
from datetime import date, datetime

from app.controladores.controlador_canjear_promocion import VALIDEZ_CODIGO, texto_beneficio
from app.persistencia.cupones_dao import CuponesDao

POR_PAGINA = 10


class ControladorCupones:

    def __init__(self):
        self.cupones_dao = CuponesDao()

    def mis_cupones(self, id_usuario, pagina):
        pendientes = {
            (c["cuit"], c["id_promocion"]): c
            for c in self.cupones_dao.pendientes(id_usuario, datetime.now() - VALIDEZ_CODIGO)
        }
        disponibles, vistos = [], set()
        for fila in self.cupones_dao.disponibles(id_usuario, date.today()):
            clave = (fila["cuit"], fila["id_promocion"])
            if clave in vistos:
                continue
            vistos.add(clave)
            pendiente = pendientes.get(clave)
            hora = str(fila["hora_inicio_prevista"])[:5].rjust(5, "0")
            disponibles.append({
                "cuit": fila["cuit"],
                "id_promocion": fila["id_promocion"],
                "titulo_promo": fila["titulo_promo"],
                "beneficio": texto_beneficio(fila),
                "nombre_local": fila["nombre_local"],
                "ciudad": fila["nombre_ciudad"],
                "fecha_fin": fila["fecha_fin"],
                "en_itinerario": f"Día {fila['dia']} · {hora}",
                "fecha_actividad": fila["fecha"],
                "codigo_pendiente": {
                    "codigo_temporal": pendiente["codigo_temporal"],
                    "vencimiento": pendiente["fecha"] + VALIDEZ_CODIGO,
                } if pendiente else None,
            })
        total, filas = self.cupones_dao.usados(id_usuario, 0, 0)
        paginas = max(1, math.ceil(total / POR_PAGINA))
        pagina = min(pagina, paginas)
        total, filas = self.cupones_dao.usados(id_usuario, POR_PAGINA, (pagina - 1) * POR_PAGINA)
        return {
            "disponibles": disponibles,
            "usados": {
                "total": total,
                "pagina": pagina,
                "paginas": paginas,
                "por_pagina": POR_PAGINA,
                "cupones": [{
                    "codigo_temporal": c["codigo_temporal"],
                    "fecha": c["fecha"],
                    "titulo_promo": c["titulo_promo"],
                    "beneficio": texto_beneficio(c),
                    "nombre_local": c["nombre_local"],
                } for c in filas],
            },
        }