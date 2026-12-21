import secrets
from datetime import date

from app import config
from app.controladores.controlador_canjear_promocion import texto_beneficio
from app.controladores.controlador_modificar_itinerario import ControladorModificarItinerario, ErrorCasoDeUso
from app.persistencia.canje_dao import CanjeDao
from app.persistencia.compartir_dao import CompartirDao

AVISO_GRUPO = "Para que alguien se sume al grupo, compartí el código de invitación"


class ControladorCompartirItinerario(ControladorModificarItinerario):

    def __init__(self):
        super().__init__()
        self.compartir_dao = CompartirDao()
        self.canje_dao = CanjeDao()

    def enlace(self, codigo):
        return f"{config.APP_URL}/?itinerario={codigo}"

    def compartir(self, id_usuario, id_itinerario):
        itinerario = self.itinerario_visible(id_usuario, id_itinerario)
        if itinerario["estado"] != "Confirmado":
            raise ErrorCasoDeUso("precondicion", "El itinerario todavía no está confirmado")
        codigo = self.compartir_dao.get_enlace(id_itinerario)
        if codigo is None:
            codigo = self.compartir_dao.asignar_enlace(id_itinerario, secrets.token_urlsafe(16))
        grupal = itinerario["id_grupo"] is not None
        return {
            "enlace": self.enlace(codigo),
            "nombre_ciudad": itinerario["nombre_ciudad"],
            "fecha_inicio": itinerario["fecha_inicio"],
            "fecha_fin": itinerario["fecha_fin"],
            "es_grupal": grupal,
            "nombre_grupo": itinerario["nombre_grupo"],
            "aviso_grupo": AVISO_GRUPO if grupal else None,
        }

    def ver_compartido(self, codigo, costos, promociones):
        itinerario = self.compartir_dao.get_por_enlace(codigo)
        if itinerario is None or itinerario["estado"] != "Confirmado":
            raise ErrorCasoDeUso("enlace", "El enlace no existe o el itinerario ya no está disponible")
        id_itinerario = itinerario["id_itinerario"]
        precios = self.compartir_dao.get_precios(id_itinerario) if costos else {}
        promos = {}
        if promociones:
            for p in self.canje_dao.promociones_del_itinerario(id_itinerario, date.today()):
                promos.setdefault(p["id_actividad"], []).append(
                    {"titulo_promo": p["titulo_promo"], "beneficio": texto_beneficio(p)})
        dias = []
        for dia in self.itinerario_dao.get_dias(id_itinerario):
            detalle = self.detalle_dia(dia)
            for actividad in detalle["actividades"]:
                id_actividad = actividad.pop("id_actividad")
                if costos:
                    precio = precios.get(id_actividad)
                    actividad["precio_estimado"] = float(precio) if precio is not None else None
                if promociones:
                    actividad["promociones"] = promos.get(id_actividad, [])
            dias.append(detalle)
        return {
            "ciudad": itinerario["nombre_ciudad"],
            "fecha_inicio": itinerario["fecha_inicio"],
            "fecha_fin": itinerario["fecha_fin"],
            "tipo": "Grupal" if itinerario["nombre_grupo"] else "Individual",
            "nombre_grupo": itinerario["nombre_grupo"],
            "presupuesto_maximo": itinerario["presupuesto_maximo"] if costos else None,
            "incluye_costos": costos,
            "incluye_promociones": promociones,
            "dias": dias,
        }