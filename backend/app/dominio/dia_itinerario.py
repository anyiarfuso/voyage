from app.dominio.actividad import Actividad
from app.dominio.dia_act import Dia_Act


class DiaItinerario:
    """DIA_ITINERARIO: entidad débil de ITINERARIOS (clave parcial: fecha)."""

    def __init__(self, fecha, dia, distancia_total_recorrida, tiempo_total_traslado):
        self.fecha = fecha
        self.dia = dia
        self.distancia_total_recorrida = distancia_total_recorrida   
        self.tiempo_total_traslado = tiempo_total_traslado           
        self.actividades = []                                       

    def agregar_actividad(self, descripcion, poi, orden, h_ini, h_fin):
        actividad = Actividad(descripcion, poi)
        self.actividades.append(Dia_Act(actividad, orden, h_ini, h_fin))