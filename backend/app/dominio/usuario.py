class Usuario:

    def __init__(self, id_usuario, nombre_completo, rol=None, estado_usuario=None):
        self.id_usuario = id_usuario
        self.nombre_completo = nombre_completo
        self.rol = rol
        self.estado_usuario = estado_usuario
        self.suscripciones = []
    def get_estado(self):
        return self.estado_usuario

    def get_rol(self):
        return self.rol
    def agregar_suscripcion(self, suscripcion):
        self.suscripciones.append(suscripcion)

    def get_suscripcion_activa(self):
        for s in self.suscripciones:
            if s.estado_suscripcion == "Activa":
                return s
        return None