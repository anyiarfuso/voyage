from datetime import date, datetime

from app.controladores.controlador_modificar_itinerario import ControladorModificarItinerario, ErrorCasoDeUso
from app.persistencia.cancelar_viaje_dao import CancelarViajeDao

CONFIRMACION = "El viaje dejará de figurar entre tus próximos viajes"


class ControladorCancelarViaje(ControladorModificarItinerario):

    def __init__(self):
        super().__init__()
        self.cancelar_dao = CancelarViajeDao()

    def validar(self, id_usuario, id_itinerario):
        itinerario = self.itinerario_visible(id_usuario, id_itinerario)
        if itinerario["estado"] == "Cancelado":
            raise ErrorCasoDeUso("precondicion", "El viaje ya está cancelado")
        if itinerario["fecha_fin"] < date.today():
            raise ErrorCasoDeUso("precondicion", "El viaje ya finalizó y no se puede cancelar")
        if itinerario["id_grupo"] is not None and itinerario["id_usuario_creador"] != id_usuario:
            raise ErrorCasoDeUso("1.a", "Solo el creador del grupo puede cancelar el viaje")
        return itinerario

    def preparar(self, id_usuario, id_itinerario):
        itinerario = self.validar(id_usuario, id_itinerario)
        grupal = itinerario["id_grupo"] is not None
        return {
            "id_itinerario": itinerario["id_itinerario"],
            "titulo": itinerario["nombre_grupo"] if grupal else itinerario["nombre_ciudad"],
            "fecha_inicio": itinerario["fecha_inicio"],
            "fecha_fin": itinerario["fecha_fin"],
            "es_grupal": grupal,
            "confirmacion": CONFIRMACION,
            "aviso_grupo": "Vamos a avisarles a los integrantes del grupo" if grupal else None,
        }

    def cancelar(self, id_usuario, id_itinerario):
        self.validar(id_usuario, id_itinerario)
        notificados = self.cancelar_dao.cancelar(id_itinerario, id_usuario, datetime.now())
        if notificados is None:
            raise ErrorCasoDeUso("precondicion", "El viaje ya no se puede cancelar")
        return {"mensaje": "El viaje fue cancelado", "notificados": notificados}