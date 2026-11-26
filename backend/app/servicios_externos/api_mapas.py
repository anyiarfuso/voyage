import requests
import re

from app import config

URL = "https://api.geoapify.com/v1/routematrix"
URL_AUTOCOMPLETAR = "https://api.geoapify.com/v1/geocode/autocomplete"

URL_GEOCODIFICAR = "https://api.geoapify.com/v1/geocode/search"
TIPOS_PRECISOS = {"building", "amenity"}  

ABREVIATURAS = {"bv": "Bulevar", "bv.": "Bulevar", "pje": "Pasaje", "pje.": "Pasaje",
                "av": "Avenida", "av.": "Avenida"}

class ApiMapas:

    def obtener_matriz_traslados(self, pois):
        puntos = [{"location": [p.longitud, p.latitud]} for p in pois]
        respuesta = requests.post(
            URL,
            params={"apiKey": config.GEOAPIFY_KEY},
            json={"mode": "walk", "sources": puntos, "targets": puntos},
            timeout=30,
        )
        respuesta.raise_for_status()

        matriz = {}
        for fila in respuesta.json()["sources_to_targets"]:
            for celda in fila:
                i, j = celda["source_index"], celda["target_index"]
                if i == j or celda.get("distance") is None:
                    continue
                matriz[(pois[i].id_poi, pois[j].id_poi)] = (int(celda["distance"]), int(celda["time"]))
        return matriz

    def geocodificar(self, direccion, ciudad, lat, lon):
        """Devuelve (lat, lon) de una dirección de la ciudad, o None si no la encuentra con precisión."""
        params = {
                        "text": f"{self._limpiar_direccion(direccion)}, {ciudad}",
            "filter": f"circle:{lon},{lat},15000", 
            "bias": f"proximity:{lon},{lat}", 
            "limit": 1,
            "format": "json",
            "apiKey": config.GEOAPIFY_KEY,
        }
        respuesta = requests.get(URL_GEOCODIFICAR, params=params, timeout=30)
        respuesta.raise_for_status()
        resultados = respuesta.json().get("results", [])
        if not resultados or resultados[0].get("result_type") not in TIPOS_PRECISOS:
            return None
        return resultados[0]["lat"], resultados[0]["lon"]
    
    def _limpiar_direccion(self, direccion):
        """'Bv. Nicasio Orono 106 esq. c/ Jujuy' -> 'Bulevar Nicasio Orono 106'"""
        direccion = re.split(r"\s+esq|\(", direccion, flags=re.IGNORECASE)[0]
        palabras = [ABREVIATURAS.get(p.lower(), p) for p in direccion.split()]
        return " ".join(palabras).strip(" .,")
    
    def buscar_ciudades(self, texto):
        """Ciudades de cualquier país cuyo nombre coincide con el texto."""
        params = {"text": texto, "type": "city", "lang": "es", "limit": 5,
                  "format": "json", "apiKey": config.GEOAPIFY_KEY}
        respuesta = requests.get(URL_AUTOCOMPLETAR, params=params, timeout=15)
        respuesta.raise_for_status()
        ciudades = []
        for c in respuesta.json().get("results", []):
            nombre = c.get("city") or c.get("name")
            if not nombre or not c.get("country"):
                continue
            ciudades.append({
                "nombre_ciudad": nombre,
                "provincia": c.get("state"),
                "pais": c["country"],
                "latitud": c["lat"],
                "longitud": c["lon"],
                "timezone": (c.get("timezone") or {}).get("name") or "UTC",
            })
        return ciudades