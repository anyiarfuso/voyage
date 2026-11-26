class Usuario:

    def __init__(self, id_usuario, nombre_completo):
        self.id_usuario = id_usuario
        self.nombre_completo = nombre_completo
        self.suscripciones = []

    def agregar_suscripcion(self, suscripcion):
        self.suscripciones.append(suscripcion)

    def get_suscripcion_activa(self):
        for s in self.suscripciones:
            if s.estado_suscripcion == "Activa":
                return s
        return None