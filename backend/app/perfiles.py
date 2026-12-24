import random
from math import sqrt

NIVELES = {"Bajo": 0.25, "Medio": 0.5, "Alto": 0.75, "Muy alto": 1.0}
PRESUPUESTOS = {"Bajo": 0.0, "Medio": 0.5, "Alto": 1.0}
RITMOS = {"Lento": 0.0, "Moderado": 0.5, "Intenso": 1.0}
NOMBRES = {"Cultura": "Culturales", "Gastronomía": "Gastronómicos", "Vida nocturna": "Nocturnos",
           "Naturaleza": "Amantes de la naturaleza"}
PESO_EXTRA = 0.5
MINIMO_VIAJEROS = 6
MAXIMO_K = 5
MUESTRA_SILHOUETTE = 400
REINICIOS = 8
ITERACIONES = 50


def armar_vector(viajero, categorias):
    preferencias, actividades = viajero["preferencias"], viajero["actividades"]
    total_actividades = sum(actividades.values())
    intereses = []
    for categoria in categorias:
        preferencia = NIVELES.get(preferencias.get(categoria), 0.0)
        uso = actividades.get(categoria, 0) / total_actividades if total_actividades else None
        if uso is None:
            intereses.append(preferencia)
        elif not preferencias:
            intereses.append(uso)
        else:
            intereses.append((preferencia + uso) / 2)
    extras = [
        PRESUPUESTOS.get(viajero.get("presupuesto"), 0.5),
        RITMOS.get(viajero.get("ritmo"), 0.5),
        viajero["viajes_grupales"] / viajero["viajes"] if viajero["viajes"] else 0.0,
    ]
    return intereses + [e * PESO_EXTRA for e in extras]


def distancia(a, b):
    return sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def promedio(puntos):
    return [sum(p[i] for p in puntos) / len(puntos) for i in range(len(puntos[0]))]


def kmeans(puntos, k, azar):
    centros = [puntos[azar.randrange(len(puntos))]]
    while len(centros) < k:
        pesos = [min(distancia(p, c) for c in centros) ** 2 for p in puntos]
        total = sum(pesos)
        if total == 0:
            break
        objetivo, acumulado = azar.random() * total, 0
        for punto, peso in zip(puntos, pesos):
            acumulado += peso
            if acumulado >= objetivo:
                centros.append(punto)
                break
    asignacion = [0] * len(puntos)
    for _ in range(ITERACIONES):
        nueva = [min(range(len(centros)), key=lambda j: distancia(p, centros[j])) for p in puntos]
        grupos = [[p for p, g in zip(puntos, nueva) if g == j] for j in range(len(centros))]
        nuevos_centros = [promedio(g) if g else centros[j] for j, g in enumerate(grupos)]
        if nueva == asignacion and nuevos_centros == centros:
            break
        asignacion, centros = nueva, nuevos_centros
    inercia = sum(distancia(p, centros[g]) ** 2 for p, g in zip(puntos, asignacion))
    return asignacion, centros, inercia


def silhouette(puntos, asignacion, azar):
    indices = list(range(len(puntos)))
    if len(indices) > MUESTRA_SILHOUETTE:
        indices = azar.sample(indices, MUESTRA_SILHOUETTE)
    grupos = set(asignacion[i] for i in indices)
    if len(grupos) < 2:
        return -1
    valores = []
    for i in indices:
        por_grupo = {}
        for j in indices:
            if i != j:
                por_grupo.setdefault(asignacion[j], []).append(distancia(puntos[i], puntos[j]))
        propio = por_grupo.get(asignacion[i])
        if not propio:
            valores.append(0)
            continue
        a = sum(propio) / len(propio)
        b = min(sum(d) / len(d) for g, d in por_grupo.items() if g != asignacion[i])
        valores.append((b - a) / max(a, b) if max(a, b) else 0)
    return sum(valores) / len(valores)


def mejor_agrupamiento(puntos, semilla=42):
    azar = random.Random(semilla)
    mejor = None
    for k in range(2, min(MAXIMO_K, len(puntos) - 1) + 1):
        candidatos = [kmeans(puntos, k, azar) for _ in range(REINICIOS)]
        asignacion, centros, _ = min(candidatos, key=lambda c: c[2])
        if len(set(asignacion)) < k:
            continue
        puntaje = silhouette(puntos, asignacion, azar)
        if mejor is None or puntaje > mejor["silhouette"]:
            mejor = {"k": k, "asignacion": asignacion, "centros": centros, "silhouette": puntaje}
    return mejor


def nivel(valor):
    return "bajo" if valor < 0.34 else "medio" if valor < 0.67 else "alto"


def nombrar(centro, categorias):
    intereses = centro[:len(categorias)]
    principal = categorias[max(range(len(categorias)), key=lambda i: intereses[i])]
    return NOMBRES.get(principal, f"Fans de {principal.lower()}"), principal


def apellido(centro, categorias):
    presupuesto, ritmo, grupal = [v / PESO_EXTRA for v in centro[len(categorias):]]
    if grupal >= 0.5:
        return "en grupo"
    if presupuesto >= 0.75:
        return "de presupuesto alto"
    if ritmo >= 0.75:
        return "intensos"
    if ritmo <= 0.25:
        return "relajados"
    return "de presupuesto bajo" if presupuesto <= 0.25 else "clásicos"


def describir(centro, categorias):
    n = len(categorias)
    orden = sorted(range(n), key=lambda i: -centro[i])[:2]
    presupuesto, ritmo, grupal = [v / PESO_EXTRA for v in centro[n:]]
    rasgos = [f"{categorias[i]} {round(centro[i] * 100)}%" for i in orden if centro[i] > 0]
    ritmo_texto = {"bajo": "lento", "medio": "moderado", "alto": "intenso"}[nivel(ritmo)]
    rasgos += [f"Presupuesto {nivel(presupuesto)}", f"Ritmo {ritmo_texto}"]
    if grupal > 0:
        rasgos.append(f"Viajes grupales {round(grupal * 100)}%")
    return rasgos


def segmentar(viajeros, categorias, semilla=42, con_ids=False):
    con_datos = [v for v in viajeros if v["preferencias"] or v["actividades"]]
    resultado = {"analizados": len(con_datos), "sin_datos": len(viajeros) - len(con_datos), "minimo": MINIMO_VIAJEROS}
    if len(con_datos) < MINIMO_VIAJEROS or not categorias:
        return {**resultado, "segmentos": [], "k": None, "silhouette": None}
    puntos = [armar_vector(v, categorias) for v in con_datos]
    mejor = mejor_agrupamiento(puntos, semilla)
    if mejor is None:
        return {**resultado, "segmentos": [], "k": None, "silhouette": None}
    segmentos = []
    for j, centro in enumerate(mejor["centros"]):
        miembros = [v for v, g in zip(con_datos, mejor["asignacion"]) if g == j]
        if not miembros:
            continue
        nombre, principal = nombrar(centro, categorias)
        segmentos.append({
            "nombre": nombre,
            "principal": principal,
            "centro": centro,
            "cantidad": len(miembros),
            "porcentaje": round(len(miembros) * 100 / len(con_datos)),
            "premium": round(sum(1 for m in miembros if m["premium"]) * 100 / len(miembros)),
            "rasgos": describir(centro, categorias),
            "ids": [m.get("id_usuario") for m in miembros],
        })
    nombres = [s["nombre"] for s in segmentos]
    for s in segmentos:
        if nombres.count(s["nombre"]) > 1:
            s["nombre"] = f"{s['nombre']} {apellido(s['centro'], categorias)}"
    vistos = {}
    for s in segmentos:
        vistos[s["nombre"]] = vistos.get(s["nombre"], 0) + 1
        if vistos[s["nombre"]] > 1:
            s["nombre"] = f"{s['nombre']} ({vistos[s['nombre']]})"
    segmentos.sort(key=lambda s: -s["cantidad"])
    for s in segmentos:
        del s["centro"]
        if not con_ids:
            del s["ids"]
    return {**resultado, "segmentos": segmentos, "k": mejor["k"], "silhouette": round(mejor["silhouette"], 2)}