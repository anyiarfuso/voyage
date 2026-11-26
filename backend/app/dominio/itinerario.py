from app.dominio.dia_itinerario import DiaItinerario


class Itinerario:
    """ITINERARIOS"""

    def __init__(self, fecha_inicio, fecha_fin, presupuesto_maximo, estado,
                 id_ciudad, id_usuario_creador, id_itinerario=None):
        self.id_itinerario = id_itinerario   
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.presupuesto_maximo = presupuesto_maximo
        self.estado = estado
        self.id_ciudad = id_ciudad
        self.id_usuario_creador = id_usuario_creador
        self.dias = []                       

    @classmethod
    def create(cls, f_ini, f_fin, presupuesto, estado, id_ciudad, id_usuario):
        return cls(f_ini, f_fin, presupuesto, estado, id_ciudad, id_usuario)

    def agregar_dia(self, fecha, nro_dia, dist, tiempo):
        dia = DiaItinerario(fecha, nro_dia, dist, tiempo)
        self.dias.append(dia)
        return dia

    def set_estado(self, estado):
        self.estado = estado