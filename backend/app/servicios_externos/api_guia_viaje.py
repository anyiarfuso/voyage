import hashlib
import re

import requests

from app import config
from app.utilidades import distancia_m

# Wikivoyage
URLS = {
    "es": "https://es.wikivoyage.org/w/api.php",
    "en": "https://en.wikivoyage.org/w/api.php",
}
CABECERAS = {"User-Agent": f"Voyage/0.1 ({config.VOYAGE_CONTACTO})"}
DISTANCIA_MAXIMA_M = 15000  

TIPOS = {
    "eat": "Gastronomía", "comer": "Gastronomía",
    "drink": "Vida nocturna", "beber": "Vida nocturna",
}
PLANTILLAS_GENERICAS = {"listing", "listado"}  

PALABRAS_DESCARTADAS = ("buffet", "tenedor libre", "comida rápida", "delivery",
                        "fast food", "all-you-can-eat")

SECCIONES_COMIDA = {"es": "Comer", "en": "Eat"}
LARGO_MAXIMO_TEXTO = 700  

CAMPOS = {
    "nombre": ("name", "nombre"),
    "direccion": ("address", "dirección", "direccion"),
    "descripcion": ("content", "descripción", "descripcion"),
    "precio": ("price", "precio"),
}


class ApiGuiaViaje:

    def traer_lugares(self, nombre_ciudad, lat, lon):
        resultado = {}
        for idioma, url in URLS.items():
            texto = self._texto_de_la_ciudad(url, nombre_ciudad, lat, lon)
            if texto is None:
                continue
            for lugar in self._lugares(texto, idioma, lat, lon):
                clave = lugar["nombre"].lower()
                if clave not in resultado:  
                    resultado[clave] = lugar
        return list(resultado.values())

    def traer_texto_comida(self, nombre_ciudad, lat, lon):
        """Lo que cuenta la guía sobre comer en la ciudad, sin la lista de lugares."""
        partes = []
        for idioma, url in URLS.items():
            texto = self._texto_de_la_ciudad(url, nombre_ciudad, lat, lon)
            if texto is None:
                continue
            seccion = self._seccion(texto, SECCIONES_COMIDA[idioma])
            if seccion:
                partes.append(seccion[:LARGO_MAXIMO_TEXTO])
        return "\n".join(partes)
 
    def _texto_de_la_ciudad(self, url, nombre_ciudad, lat, lon):
        pagina = self._pagina(url, {"titles": nombre_ciudad, "redirects": 1})
        if pagina is None or not self._es_la_ciudad(pagina, lat, lon):
            
            pagina = self._pagina(url, {"generator": "geosearch", "ggscoord": f"{lat}|{lon}",
                                        "ggsradius": 10000, "ggslimit": 20})
        if pagina is None or not self._es_la_ciudad(pagina, lat, lon):
            return None
        return pagina["revisions"][0]["slots"]["main"]["content"]

    def _pagina(self, url, filtro):
        params = {"action": "query", "format": "json", "formatversion": 2,
                  "prop": "coordinates|pageprops|revisions",
                  "rvprop": "content", "rvslots": "main", **filtro}
        respuesta = requests.get(url, params=params, headers=CABECERAS, timeout=30)
        respuesta.raise_for_status()
        paginas = respuesta.json().get("query", {}).get("pages", [])
        
        paginas = [p for p in paginas if "revisions" in p]
        if not paginas:
            return None
        return max(paginas, key=lambda p: len(p["revisions"][0]["slots"]["main"]["content"]))

    def _es_la_ciudad(self, pagina, lat, lon):
        if "disambiguation" in pagina.get("pageprops", {}):
            return False
        coordenadas = pagina.get("coordinates")
        if not coordenadas:
            return False
        c = coordenadas[0]
        return distancia_m(lat, lon, c["lat"], c["lon"]) <= DISTANCIA_MAXIMA_M

    def _lugares(self, texto, idioma, lat, lon):
        lugares = []
        for plantilla in self._plantillas(texto):
            tipo, datos = self._parametros(plantilla)
            if tipo in PLANTILLAS_GENERICAS:
                tipo = datos.get("type") or datos.get("tipo") or ""
            categoria = TIPOS.get(tipo.lower())
            if categoria is None:
                continue
            nombre = self._limpiar(self._campo(datos, "nombre"))
            if not nombre:
                continue
            descripcion = self._limpiar(self._campo(datos, "descripcion"))
            if not descripcion:
                continue  
            if any(palabra in descripcion.lower() for palabra in PALABRAS_DESCARTADAS):
                continue  
            latitud, longitud = self._numero(datos.get("lat")), self._numero(datos.get("long"))
            if latitud is not None and longitud is not None:
                if distancia_m(lat, lon, latitud, longitud) > DISTANCIA_MAXIMA_M:
                    latitud = longitud = None  
            else:
                latitud = longitud = None
            lugares.append({
                "id_externo": "wv-" + hashlib.md5(f"{idioma}:{nombre}".encode()).hexdigest()[:12],
                "nombre": nombre,
                "latitud": latitud,
                "longitud": longitud,
                "categoria": categoria,
                "direccion": self._limpiar(self._campo(datos, "direccion"))[:200] or None,
                "descripcion": descripcion,
                "precio": self._limpiar(self._campo(datos, "precio")) or None,
                "id_wikidata": datos.get("wikidata") or None,
            })
        return lugares

    def _seccion(self, texto, titulo):
        """Texto corrido de una sección (por ejemplo == Comer ==), sin plantillas ni listas."""
        encontrada = re.search(rf"^==\s*{titulo}\s*==\s*$(.*?)(?=^==[^=]|\Z)",
                               texto, re.MULTILINE | re.DOTALL)
        if not encontrada:
            return ""
        contenido = encontrada.group(1)
        for plantilla in self._plantillas(contenido):
            contenido = contenido.replace("{{" + plantilla + "}}", "")
        lineas = [l.strip() for l in contenido.splitlines()]
        lineas = [l for l in lineas if l and not l.startswith(("*", "=", "[[File", "[[Archivo",
                                                                 "[[Imagen", "[[Image"))]
        return self._limpiar(" ".join(lineas))

    def _plantillas(self, texto):
        """Devuelve lo que hay dentro de cada {{ ... }} de primer nivel."""
        encontradas, nivel, inicio, i = [], 0, 0, 0
        while i < len(texto) - 1:
            par = texto[i:i + 2]
            if par == "{{":
                if nivel == 0:
                    inicio = i + 2
                nivel += 1
                i += 2
            elif par == "}}" and nivel > 0:
                nivel -= 1
                if nivel == 0:
                    encontradas.append(texto[inicio:i])
                i += 2
            else:
                i += 1
        return encontradas

    def _parametros(self, plantilla):
        """'eat | name=X | lat=1' -> ('eat', {'name': 'X', 'lat': '1'})"""
        partes, actual, nivel, i = [], "", 0, 0
        while i < len(plantilla):
            par = plantilla[i:i + 2]
            if par in ("{{", "[["):
                nivel += 1
                actual += par
                i += 2
            elif par in ("}}", "]]"):
                nivel -= 1
                actual += par
                i += 2
            elif plantilla[i] == "|" and nivel == 0:  
                partes.append(actual)
                actual = ""
                i += 1
            else:
                actual += plantilla[i]
                i += 1
        partes.append(actual)

        datos = {}
        for parte in partes[1:]:
            if "=" in parte:
                clave, valor = parte.split("=", 1)
                datos[clave.strip().lower()] = valor.strip()
        return partes[0].strip().lower(), datos

    def _campo(self, datos, campo):
        for nombre in CAMPOS[campo]:
            if datos.get(nombre):
                return datos[nombre]
        return ""

    def _limpiar(self, texto):
        """Saca el formato de Wikipedia: [[a|b]] -> b, [[a]] -> a, ''x'' -> x, {{...}} -> nada."""
        texto = re.sub(r"\{\{[^{}]*\}\}", "", texto)
        texto = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", texto)
        texto = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", texto)
        texto = re.sub(r"<[^>]+>", "", texto)
        texto = texto.replace("'''", "").replace("''", "")
        return re.sub(r"\s+", " ", texto).strip()  

    def _numero(self, valor):
        try:
            return float(valor)
        except (TypeError, ValueError):
            return None