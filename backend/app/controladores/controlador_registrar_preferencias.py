from app.persistencia.preferencia_dao import PreferenciaDao

MINIMO_CATEGORIAS = 3


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorRegistrarPreferencias:

    def __init__(self):
        self.preferencia_dao = PreferenciaDao()

    def obtener_preferencias(self, id_usuario):
        return {
            "categorias": self.preferencia_dao.get_categorias_activas(),
            "preferencias": self.preferencia_dao.get_preferencias(id_usuario),
            "edad": self.preferencia_dao.get_edad(id_usuario),
        }

    def registrar_preferencias(self, id_usuario, seleccion, presupuesto, ritmo, edad):
        activas = {c["id_categoria"]: c["nombre_categoria"] for c in self.preferencia_dao.get_categorias_activas()}
        niveles = {}
        for id_categoria, nivel in seleccion:
            if id_categoria in activas:
                niveles[id_categoria] = (activas[id_categoria], nivel)

        if len(niveles) < MINIMO_CATEGORIAS:
            raise ErrorCasoDeUso("3.a", "Debe seleccionar al menos 3 categorías")

        self.preferencia_dao.guardar(id_usuario, niveles, presupuesto, ritmo, edad)
        return {"mensaje": "Preferencias registradas correctamente"}