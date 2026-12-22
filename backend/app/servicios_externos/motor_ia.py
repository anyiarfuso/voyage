import json
import time as reloj_sistema
from datetime import time

import requests

from app import config
from app.utilidades import describir_traslado

URL = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
MODELO_DE_RESPALDO = "gemini-flash-lite-latest"   
MOMENTOS = ("mañana", "tarde", "noche")

HORA_INICIO = {"mañana": 9 * 60 + 30, "tarde": 13 * 60, "noche": 20 * 60}
FIN_DEL_DIA = 23 * 60 + 59
DURACION_POR_CATEGORIA = {"Cultura": 90, "Gastronomía": 75, "Vida nocturna": 90, "Naturaleza": 60}


class ErrorMotorIA(Exception):
    pass


class MotorIA:

    def ejecutar_optimizacion(self, pois, geo_datos, presupuesto, cant_dias, comida_tipica=""):
        reparto = self._reparto(pois, cant_dias)
        prompt = self._armar_prompt(pois, geo_datos, presupuesto, cant_dias, reparto, comida_tipica)
        for intento in range(2):  
            respuesta = self._consultar_gemini(prompt)
            try:
                datos_opt = self._convertir(respuesta, pois, cant_dias, reparto)
                break
            except ErrorMotorIA:
                if intento == 1:
                    raise
        for dia in datos_opt:
            self._armar_horarios(dia, geo_datos)
        return datos_opt

    def _reparto(self, pois, cant_dias):
        por_dia = max(1, min(7, len(pois) // cant_dias))
        gastronomia = sum(1 for p in pois if p.categoria == "Gastronomía")
        hay_comidas = gastronomia >= 2 * cant_dias and por_dia >= 4
        hay_bares = sum(1 for p in pois if p.categoria == "Vida nocturna") >= cant_dias
        manana = 2 if por_dia >= 3 else 1
        comidas = 2 if hay_comidas else 0
        noche = 1 if (hay_bares or not hay_comidas) and por_dia - manana - comidas >= 1 else 0
        tarde = max(0, por_dia - manana - comidas - noche)
        return {"manana": manana, "tarde": tarde, "noche": noche, "comidas": hay_comidas, "por_dia": por_dia}

    def _armar_prompt(self, pois, geo_datos, presupuesto, cant_dias, reparto, comida_tipica):
        lugares = [{"id": p.id_poi, "nombre": p.nombre, "categoria": p.categoria,
                    "popularidad": float(p.popularidad_score or 0),
                    "descripcion": (p.descripcion or "")[:150]} for p in pois]
        distancias_km = {
            p.id_poi: {q.id_poi: round(geo_datos[(p.id_poi, q.id_poi)][0] / 1000, 1)
                       for q in pois if q.id_poi != p.id_poi}
            for p in pois
        }

        if reparto["comidas"]:
            comidas = """- "almuerzo" y "cena": un lugar de categoría "Gastronomía" cada uno. Elegí según la
  "descripcion" restaurantes, parrillas o bodegones para sentarse a comer; evitá comida
  rápida, delivery y buffets.
- Fuera del almuerzo y la cena, como máximo un lugar de "Gastronomía" por día y solo en la
  "tarde": una heladería, café o confitería para merendar, si es algo típico de la ciudad."""
            forma_comidas = '"almuerzo": 0, "cena": 0, '
        else:
            comidas = ""
            forma_comidas = ""

        if comida_tipica:
            tipico = f"""
Lo que cuenta la guía de viaje sobre comer en esta ciudad (usalo para elegir lo típico:
si menciona un plato, un postre o un tipo de lugar, preferí los lugares de la lista que
lo ofrezcan según su "descripcion"):
{comida_tipica}
"""
        else:
            tipico = ""

        return f"""Sos el planificador de viajes de la app Voyage.
Armá un itinerario de {cant_dias} día(s) usando SOLO los lugares de la lista (por su "id").

Cada día tiene, en este orden:
- "manana": {reparto["manana"]} lugar(es) para la mañana.
{'- "almuerzo": 1 lugar.' if reparto["comidas"] else ""}
- "tarde": {reparto["tarde"]} lugar(es) para la tarde.
{'- "cena": 1 lugar.' if reparto["comidas"] else ""}
- "noche": {reparto["noche"]} lugar(es) para la noche.

Reglas:
- No repitas lugares.
{comidas}
- "noche": solo bares, pubs o teatros. Nunca museos, iglesias, plazas ni parques.
- Preferí los lugares de "Gastronomía" y "Vida nocturna" que tengan descripción: los que
  no tienen son menos conocidos.
- Agrupá cada día por zona usando la tabla de distancias (km) para minimizar traslados.
- De día: museos, iglesias y edificios; parques y plazas a la mañana o a la tarde.
- Priorizá los lugares con mayor popularidad.
- Presupuesto del viajero: {presupuesto}. Si es "Bajo", preferí lugares de acceso libre
  (plazas, parques, iglesias, monumentos al aire libre).
- "titulo": corto y descriptivo, sin "Día 1" ni el número de día.
- "descripciones": para cada id elegido, una frase corta y concreta en español sobre qué
  hacer o ver ahí.

{tipico}
Lugares:
{json.dumps(lugares, ensure_ascii=False)}

Distancias entre lugares (km), por id:
{json.dumps(distancias_km)}

Respondé solo con JSON con esta forma (los números son ids de la lista):
{{"dias": [{{"dia": 1, "titulo": "...", "manana": [0, 0], {forma_comidas}"tarde": [0], "noche": [0],
  "descripciones": {{"0": "..."}}}}]}}"""

    def _consultar_gemini(self, prompt):
        cuerpo = {"contents": [{"parts": [{"text": prompt}]}],
                  "generationConfig": {"responseMimeType": "application/json"}}
        for modelo in (config.GEMINI_MODEL, MODELO_DE_RESPALDO):
            for intento in range(2):
                try:
                    respuesta = requests.post(URL.format(modelo=modelo), json=cuerpo, timeout=90,
                                              headers={"x-goog-api-key": config.GEMINI_API_KEY})
                except requests.RequestException:
                    break  
                if respuesta.status_code == 200:
                    texto = respuesta.json()["candidates"][0]["content"]["parts"][0]["text"]
                    return json.loads(texto)
                if respuesta.status_code in (429, 503):  
                    reloj_sistema.sleep(5 * (intento + 1))
                    continue
                break 
        raise ErrorMotorIA("Gemini no está disponible en este momento")

    def _convertir(self, respuesta, pois, cant_dias, reparto):
        por_id = {p.id_poi: p for p in pois}
        if isinstance(respuesta, list):
            if len(respuesta) == 1 and isinstance(respuesta[0], dict) and "dias" in respuesta[0]:
                respuesta = respuesta[0]
            else:
                respuesta = {"dias": respuesta}
        if not isinstance(respuesta, dict):
            raise ErrorMotorIA("la IA devolvió un formato inesperado")
        dias = respuesta.get("dias", [])
        if not isinstance(dias, list) or not dias:
            raise ErrorMotorIA("la IA no devolvió ningún día")
        dias = [d if isinstance(d, dict) else {} for d in dias[:cant_dias]]
        dias += [{} for _ in range(cant_dias - len(dias))]

        usados = set()
        datos_opt = []
        for numero, dia in enumerate(dias, start=1):
            partes = [("manana", "mañana"), ("almuerzo", "tarde"), ("tarde", "tarde"),
                      ("cena", "noche"), ("noche", "noche")]
            descripciones = dia.get("descripciones", {})
            actividades = []
            for clave, momento in partes:
                ids = dia.get(clave, [])
                if not isinstance(ids, list):
                    ids = [ids]
                for id_poi in ids:
                    poi = por_id.get(id_poi)
                    if poi is None:
                        continue
                    es_comida = clave in ("almuerzo", "cena")
                    if es_comida and (poi.id_poi in usados or poi.categoria != "Gastronomía"):
                        poi = self._otro_lugar_para_comer(pois, usados)
                        if poi is None:
                            continue
                    elif poi.id_poi in usados:
                        continue 
                    usados.add(poi.id_poi)
                    actividades.append({"poi": poi, "momento": momento,
                                        "descripcion": descripciones.get(str(id_poi), "")})
            datos_opt.append({"dia": numero, "titulo": dia.get("titulo", ""),
                              "actividades": actividades})
        self._completar_dias_vacios(datos_opt, pois, usados, reparto)
        if any(not d["actividades"] for d in datos_opt):
            raise ErrorMotorIA("no hay lugares suficientes para todos los días")
        return datos_opt

    def _completar_dias_vacios(self, datos_opt, pois, usados, reparto):
        de_dia = [p for p in pois if p.categoria not in ("Gastronomía", "Vida nocturna")] or list(pois)
        cantidad = max(1, min(3, reparto["por_dia"]))
        veces = {p.id_poi: 0 for p in de_dia}
        for dia in datos_opt:
            for a in dia["actividades"]:
                if a["poi"].id_poi in veces:
                    veces[a["poi"].id_poi] += 1
        for dia in datos_opt:
            if dia["actividades"]:
                continue
            libres = [p for p in de_dia if p.id_poi not in usados]
            repetidos = sorted((p for p in de_dia if p.id_poi in usados), key=lambda p: veces[p.id_poi])
            elegidos = (libres + repetidos)[:cantidad]
            for i, poi in enumerate(elegidos):
                usados.add(poi.id_poi)
                veces[poi.id_poi] += 1
                dia["actividades"].append({"poi": poi, "momento": "mañana" if i == 0 else "tarde",
                                           "descripcion": (poi.descripcion or "")[:150]})
            if not dia["titulo"]:
                dia["titulo"] = "Recorrido libre por la ciudad"

    def _otro_lugar_para_comer(self, pois, usados):
        """El primer lugar de Gastronomía que todavía no se usó (vienen ordenados por relevancia)."""
        for p in pois:
            if p.categoria == "Gastronomía" and p.id_poi not in usados:
                return p
        return None

    def _armar_horarios(self, dia, geo_datos):
        orden_momentos = {"mañana": 0, "tarde": 1, "noche": 2}
        actividades = sorted(dia["actividades"], key=lambda a: orden_momentos[a["momento"]])

        reloj = HORA_INICIO["mañana"]
        anterior = None
        distancia_total = 0
        tiempo_total = 0
        resultado = []

        for a in actividades:
            poi = a["poi"]
            inicio = reloj
            traslado = None
            if anterior is not None:
                metros, segundos = geo_datos[(anterior.id_poi, poi.id_poi)]
                traslado = describir_traslado(metros, segundos)
                inicio += traslado["minutos"]

            inicio = max(inicio, HORA_INICIO[a["momento"]]) 
            inicio = -(-inicio // 5) * 5                    
            fin = inicio + self._duracion(poi)
            if fin > FIN_DEL_DIA:
                break 

            if traslado is not None:
                distancia_total += metros
                tiempo_total += traslado["minutos"]
            a["orden"] = len(resultado) + 1
            a["h_ini"] = self._a_hora(inicio)
            a["h_fin"] = self._a_hora(fin)
            a["traslado"] = traslado
            resultado.append(a)
            reloj = fin
            anterior = poi

        dia["actividades"] = resultado
        dia["distancia_km"] = round(distancia_total / 1000, 2)
        dia["tiempo_traslado_min"] = tiempo_total

    def _duracion(self, poi):
        if poi.tiempo_prom_estimado:
            return poi.tiempo_prom_estimado
        return DURACION_POR_CATEGORIA.get(poi.categoria, 60)

    def _a_hora(self, minutos):
        return time(minutos // 60, minutos % 60)