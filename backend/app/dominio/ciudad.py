from datetime import datetime, timedelta

DIAS_VALIDEZ_POIS = 7  


class Ciudad:

    def __init__(self, id_ciudad, nombre_ciudad, latitud_centro, longitud_centro,
                 fecha_actualizacion_pois):
        self.id_ciudad = id_ciudad
        self.nombre_ciudad = nombre_ciudad
        self.latitud_centro = latitud_centro
        self.longitud_centro = longitud_centro
        self.fecha_actualizacion_pois = fecha_actualizacion_pois

    def pois_vencidos(self):
        if self.fecha_actualizacion_pois is None:
            return True
        return datetime.now() - self.fecha_actualizacion_pois > timedelta(days=DIAS_VALIDEZ_POIS)