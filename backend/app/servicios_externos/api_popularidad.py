from datetime import date
from urllib.parse import quote

import requests

from app import config
from app.utilidades import distancia_m

CABECERAS = {"User-Agent": f"Voyage/0.1 (proyecto final UTN; {config.VOYAGE_CONTACTO})"}
DISTANCIA_MAXIMA_M = 2000
TIPOS_QUE_NO_SON_LUGARES = {
    "Q5": "persona",
    "Q11032": "periódico",
    "Q1110794": "diario",
    "Q43229": "organización",
    "Q4830453": "empresa",
    "Q783794": "compañía",
}

class ApiPopularidad:

    def agregar_popularidad(self, lugares):
        ids = [l["id_wikidata"] for l in lugares if l["id_wikidata"]]
        articulos = self._articulos(ids)
        for l in lugares:
            articulo = articulos.get(l["id_wikidata"])
            if articulo and self._es_del_lugar(articulo, l):
                wiki, titulo = articulo["wiki"], articulo["titulo"]
                l["popularidad"] = self._visitas(wiki, titulo)
                nombre_wiki = titulo.split(" (")[0]   
                if nombre_wiki.lower() not in l["nombre"].lower():
                    l["nombre"] = nombre_wiki
            else:
                l["popularidad"] = 0

    def _es_del_lugar(self, articulo, lugar):
        if articulo["tipos"] & TIPOS_QUE_NO_SON_LUGARES.keys():
            return False 
        if articulo["latitud"] is None:
            return False  
        d = distancia_m(articulo["latitud"], articulo["longitud"], lugar["latitud"], lugar["longitud"])
        return d <= DISTANCIA_MAXIMA_M

    def _articulos(self, ids):
        """Devuelve {id_wikidata: {wiki, titulo, latitud, longitud}}, prefiriendo Wikipedia en español."""
        articulos = {}
        for i in range(0, len(ids), 50):
            respuesta = requests.get(
                "https://www.wikidata.org/w/api.php",
                params={"action": "wbgetentities", "ids": "|".join(ids[i:i + 50]),
                        "props": "sitelinks|claims", "sitefilter": "eswiki|enwiki", "format": "json"},
                headers=CABECERAS, timeout=20,
            )
            respuesta.raise_for_status()
            for id_wikidata, entidad in respuesta.json().get("entities", {}).items():
                links = entidad.get("sitelinks", {})
                if "eswiki" in links:
                    wiki, titulo = "es.wikipedia", links["eswiki"]["title"]
                elif "enwiki" in links:
                    wiki, titulo = "en.wikipedia", links["enwiki"]["title"]
                else:
                    continue
                latitud, longitud = self._coordenadas(entidad)
                articulos[id_wikidata] = {"wiki": wiki, "titulo": titulo,
                                          "latitud": latitud, "longitud": longitud,
                                          "tipos": self._tipos(entidad)}
        return articulos

    def _coordenadas(self, entidad):
        """Las coordenadas están en la propiedad P625 de Wikidata."""
        try:
            valor = entidad["claims"]["P625"][0]["mainsnak"]["datavalue"]["value"]
            return valor["latitude"], valor["longitude"]
        except (KeyError, IndexError):
            return None, None
    
    def _tipos(self, entidad):
        """Los valores de la propiedad P31 ("es un/a") de Wikidata."""
        tipos = set()
        for afirmacion in entidad.get("claims", {}).get("P31", []):
            try:
                tipos.add(afirmacion["mainsnak"]["datavalue"]["value"]["id"])
            except KeyError:
                pass
        return tipos

    def _visitas(self, wiki, titulo):
        """Visitas al artículo en los últimos 12 meses completos."""
        hoy = date.today()
        fin = date(hoy.year, hoy.month, 1)
        inicio = date(fin.year - 1, fin.month, 1)
        url = (
            "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
            f"{wiki}/all-access/user/{quote(titulo.replace(' ', '_'), safe='')}/monthly/"
            f"{inicio:%Y%m%d}00/{fin:%Y%m%d}00"
        )
        try:
            respuesta = requests.get(url, headers=CABECERAS, timeout=10)
            respuesta.raise_for_status()
            return sum(item["views"] for item in respuesta.json().get("items", []))
        except requests.RequestException:
            return 0