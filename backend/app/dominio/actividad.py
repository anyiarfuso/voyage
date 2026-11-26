class Actividad:
    """ACTIVIDADES: qué se hace en un punto de interés (ACT_POI)."""

    def __init__(self, descripcion, poi, id_actividad=None):
        self.id_actividad = id_actividad   
        self.descripcion = descripcion
        self.poi = poi