import math
from datetime import date

from app.controladores.controlador_canjear_promocion import texto_beneficio
from app.persistencia.promocion_dao import PromocionDao
from app.persistencia.visibilidad_dao import VisibilidadDao

PESTANIAS = {
    "Activas": ("Activa", "Programada"),
    "Pausadas": ("Pausada",),
    "Vencidas": ("Finalizada",),
}
POR_PAGINA = 10


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorVisibilidadPromocion:

    def __init__(self):
        self.promocion_dao = PromocionDao()
        self.visibilidad_dao = VisibilidadDao()

    def listar(self, id_usuario, filtro, pagina=1):
        if filtro not in PESTANIAS:
            raise ErrorCasoDeUso("filtro", "El filtro no es válido")
        comercio = self.verificar_comercio(id_usuario)
        self.visibilidad_dao.actualizar_estados(comercio["cuit"], date.today())
        promociones = self.visibilidad_dao.listar(comercio["cuit"])
        de_la_pestania = [p for p in promociones if p["estado"] in PESTANIAS[filtro]]
        paginas = max(1, math.ceil(len(de_la_pestania) / POR_PAGINA))
        pagina = min(pagina, paginas)
        inicio = (pagina - 1) * POR_PAGINA
        return {
            "nombre_local": comercio["nombre_local"],
            "filtro": filtro,
            "pagina": pagina,
            "paginas": paginas,
            "total": len(de_la_pestania),
            "por_pagina": POR_PAGINA,
            "cantidades": {p: sum(1 for x in promociones if x["estado"] in estados) for p, estados in PESTANIAS.items()},
            "promociones": [{
                "id_promocion": p["id_promocion"],
                "titulo_promo": p["titulo_promo"],
                "descripcion": p["descripcion"],
                "tipo_beneficio": p["tipo_beneficio"],
                "beneficio": texto_beneficio(p),
                "fecha_inicio": p["fecha_inicio"],
                "fecha_fin": p["fecha_fin"],
                "estado": p["estado"],
                "cantidad_canjes": p["cantidad_canjes"],
                "cantidad_max_canjes": p["cantidad_max_canjes"],
                "visible": bool(p["visible"]),
                "puede_cambiar": p["estado"] in PESTANIAS["Activas"],
            } for p in de_la_pestania[inicio:inicio + POR_PAGINA]],
        }

    def cambiar_visibilidad(self, id_usuario, id_promocion, visible):
        comercio = self.verificar_comercio(id_usuario)
        hoy = date.today()
        self.visibilidad_dao.actualizar_estados(comercio["cuit"], hoy)
        resultado = self.visibilidad_dao.cambiar_visibilidad(comercio["cuit"], id_promocion, visible, hoy)
        if resultado == "inexistente":
            raise ErrorCasoDeUso("promocion", "La promoción no existe")
        if resultado == "Pausada":
            raise ErrorCasoDeUso("1.a", "La promoción fue pausada por Vyntex y no se puede mostrar")
        if resultado != "ok":
            raise ErrorCasoDeUso("estado", "Solo se puede cambiar la visibilidad de promociones activas o programadas")
        return {
            "id_promocion": id_promocion,
            "visible": visible,
            "mensaje": "La promoción vuelve a verse" if visible else "La promoción quedó oculta",
        }

    def verificar_comercio(self, id_usuario):
        comercio = self.promocion_dao.get_comercio(id_usuario)
        if comercio is None:
            raise ErrorCasoDeUso("comercio", "Todavía no registraste tu comercio")
        if comercio["estado_solicitud"] != "Aprobada":
            raise ErrorCasoDeUso("aprobacion", "Tu solicitud de alta todavía no fue aprobada")
        return comercio