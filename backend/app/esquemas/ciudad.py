from pydantic import BaseModel


class CiudadElegida(BaseModel):
    """La ciudad que el usuario eligió entre los resultados de la búsqueda."""
    nombre_ciudad: str
    pais: str
    latitud: float
    longitud: float
    timezone: str