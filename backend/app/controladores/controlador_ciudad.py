from app.persistencia.ciudad_dao import CiudadDao
from app.servicios_externos.api_mapas import ApiMapas


class ControladorCiudad:

    def __init__(self):
        self.ciudad_dao = CiudadDao()
        self.api_mapas = ApiMapas()

    def buscar(self, texto):
        """Ciudades de cualquier lugar del mundo que coinciden con lo que escribió el usuario."""
        return self.api_mapas.buscar_ciudades(texto)

    def seleccionar(self, nombre_ciudad, pais, latitud, longitud, timezone):
        """Si la ciudad ya está en la base devuelve su id; si no, la agrega.
        Los lugares de una ciudad nueva se traen al generar el primer itinerario (RN7)."""
        id_ciudad = self.ciudad_dao.get_or_create(nombre_ciudad, pais, latitud, longitud, timezone)
        return {"id_ciudad": id_ciudad, "nombre_ciudad": nombre_ciudad, "pais": pais}