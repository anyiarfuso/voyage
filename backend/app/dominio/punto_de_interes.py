class Punto_De_Interes:

    def __init__(self, id_poi, nombre, descripcion, latitud, longitud,
                 popularidad_score, tiempo_prom_estimado, categoria):
        self.id_poi = id_poi
        self.nombre = nombre
        self.descripcion = descripcion
        self.latitud = latitud
        self.longitud = longitud
        self.popularidad_score = popularidad_score
        self.tiempo_prom_estimado = tiempo_prom_estimado
        self.categoria = categoria