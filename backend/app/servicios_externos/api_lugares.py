import requests

from app import config

URL = "https://api.opentripmap.com/0.1/en/places/radius"
RADIO_KM = 8

CATEGORIAS = {
    "Vida nocturna": {"bars", "pubs", "nightclubs"},
    "Gastronomía": {"foods"},
    "Naturaleza": {"natural", "gardens_and_parks", "beaches"},
    "Cultura": {"cultural", "museums", "theatres_and_entertainments",
                "historic", "architecture", "religion"},
}

TIPOS_DESCARTADOS = {"fast_food", "food_courts", "picnic_site"}


class ApiLugares:

    def traer_lugares(self, lat, lon, con_comida=True):
        lugares = self._buscar(lat, lon, RADIO_KM * 1000, "interesting_places", rate="2")
        if con_comida:
            lugares += self._buscar(lat, lon, 3000, "foods", limit=150)
        resultado = {}
        for l in lugares:
            if not l.get("name"):
                continue
            kinds = set(l.get("kinds", "").split(","))
            if kinds & TIPOS_DESCARTADOS:      
                continue
            categoria = self._categoria(kinds)
            if categoria is None:
                continue
            clave = l.get("wikidata") or l["xid"]  
            if clave in resultado:
                continue
            resultado[clave] = {
                "id_externo": l["xid"],
                "nombre": l["name"],
                "latitud": l["point"]["lat"],
                "longitud": l["point"]["lon"],
                "categoria": categoria,
                "id_wikidata": l.get("wikidata"),
            }
        return list(resultado.values())

    def _buscar(self, lat, lon, radio_m, kinds, rate=None, limit=500):
        params = {"radius": radio_m, "lat": lat, "lon": lon, "kinds": kinds,
                  "format": "json", "limit": limit, "apikey": config.OPENTRIPMAP_KEY}
        if rate:
            params["rate"] = rate
        respuesta = requests.get(URL, params=params, timeout=30)
        respuesta.raise_for_status()
        return respuesta.json()

    def _categoria(self, kinds):
        for nombre, tipos in CATEGORIAS.items():
            if kinds & tipos:
                return nombre
        return None