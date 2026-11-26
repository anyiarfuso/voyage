from datetime import date


class Suscripcion:

    def __init__(self, id_suscripcion, fecha_vencimiento, estado_suscripcion):
        self.id_suscripcion = id_suscripcion
        self.fecha_vencimiento = fecha_vencimiento
        self.estado_suscripcion = estado_suscripcion

    def es_premium(self):
        return self.estado_suscripcion == "Activa" and self.fecha_vencimiento >= date.today()