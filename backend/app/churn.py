import random
from math import exp, sqrt

FACTORES = ["inactividad", "sin_viaje_proximo", "viajes", "canjes", "antiguedad", "renovaciones", "consultas"]
NOMBRES_FACTORES = {
    "inactividad": "Días sin usar la app",
    "sin_viaje_proximo": "No tener viajes próximos",
    "viajes": "Viajes armados",
    "canjes": "Cupones usados",
    "antiguedad": "Meses de suscripción",
    "renovaciones": "Renovaciones anteriores",
    "consultas": "Consultas a soporte",
}
MINIMO_ENTRENAMIENTO = 20
MINIMO_POR_CLASE = 4
ITERACIONES = 1500
APRENDIZAJE = 0.1
REGULARIZACION = 0.01
PARTES_VALIDACION = 5
UMBRAL_ALTO = 0.6
UMBRAL_MEDIO = 0.35
MINIMA_CONTRIBUCION = 0.15


def sigmoide(z):
    if z < -30:
        return 0.0
    if z > 30:
        return 1.0
    return 1 / (1 + exp(-z))


def vector(fila):
    return [float(fila[f]) for f in FACTORES]


def escalar(x, medias, desvios):
    return [(v - m) / d for v, m, d in zip(x, medias, desvios)]


def entrenar(filas):
    datos = [vector(f) for f in filas]
    etiquetas = [1.0 if f["abandono"] else 0.0 for f in filas]
    n = len(datos)
    medias = [sum(col) / n for col in zip(*datos)]
    desvios = [sqrt(sum((v - m) ** 2 for v in col) / n) or 1.0 for col, m in zip(zip(*datos), medias)]
    escalados = [escalar(x, medias, desvios) for x in datos]
    pesos = [0.0] * len(FACTORES)
    sesgo = 0.0
    for _ in range(ITERACIONES):
        gradientes = [0.0] * len(FACTORES)
        gradiente_sesgo = 0.0
        for x, y in zip(escalados, etiquetas):
            error = sigmoide(sesgo + sum(w * v for w, v in zip(pesos, x))) - y
            for j, v in enumerate(x):
                gradientes[j] += error * v
            gradiente_sesgo += error
        pesos = [w - APRENDIZAJE * (g / n + REGULARIZACION * w) for w, g in zip(pesos, gradientes)]
        sesgo -= APRENDIZAJE * gradiente_sesgo / n
    return {"medias": medias, "desvios": desvios, "pesos": pesos, "sesgo": sesgo}


def probabilidad(modelo, fila):
    x = escalar(vector(fila), modelo["medias"], modelo["desvios"])
    return sigmoide(modelo["sesgo"] + sum(w * v for w, v in zip(modelo["pesos"], x)))


def puede_entrenar(filas):
    abandonos = sum(1 for f in filas if f["abandono"])
    return len(filas) >= MINIMO_ENTRENAMIENTO and min(abandonos, len(filas) - abandonos) >= MINIMO_POR_CLASE


def validar(filas, semilla=42):
    mezcladas = list(filas)
    random.Random(semilla).shuffle(mezcladas)
    aciertos = 0
    for parte in range(PARTES_VALIDACION):
        prueba = mezcladas[parte::PARTES_VALIDACION]
        entrenamiento = [f for i, f in enumerate(mezcladas) if i % PARTES_VALIDACION != parte]
        if not puede_entrenar(entrenamiento):
            return None
        modelo = entrenar(entrenamiento)
        aciertos += sum(1 for f in prueba if (probabilidad(modelo, f) >= 0.5) == bool(f["abandono"]))
    return round(aciertos * 100 / len(mezcladas))


def nivel(p):
    if p >= UMBRAL_ALTO:
        return "Alto"
    if p >= UMBRAL_MEDIO:
        return "Medio"
    return "Bajo"


def plural(cantidad, uno, varios):
    return f"{cantidad} {uno if cantidad == 1 else varios}"


def motivo(factor, valor):
    valor = int(round(valor))
    if factor == "inactividad":
        return f"Hace {plural(valor, 'día', 'días')} que no usa Voyage"
    if factor == "sin_viaje_proximo":
        return "No tiene viajes planificados"
    if factor == "viajes":
        return "No armó viajes en los últimos meses" if valor == 0 else f"Armó solo {plural(valor, 'viaje', 'viajes')} últimamente"
    if factor == "canjes":
        return "No usó cupones en los últimos 90 días" if valor == 0 else f"Usó solo {plural(valor, 'cupón', 'cupones')} en 90 días"
    if factor == "antiguedad":
        return "Es su primer mes de suscripción" if valor <= 1 else f"Lleva {valor} meses suscripto"
    if factor == "renovaciones":
        return "Nunca renovó su suscripción" if valor == 0 else f"Renovó solo {plural(valor, 'vez', 'veces')}"
    return f"Hizo {plural(valor, 'consulta', 'consultas')} a soporte"


def explicar(modelo, fila, cantidad=2):
    x = escalar(vector(fila), modelo["medias"], modelo["desvios"])
    aportes = sorted(
        ((w * v, factor) for w, v, factor in zip(modelo["pesos"], x, FACTORES) if w * v >= MINIMA_CONTRIBUCION),
        reverse=True,
    )
    return [motivo(factor, fila[factor]) for _, factor in aportes[:cantidad]]


def importancia(modelo, cantidad=3):
    orden = sorted(zip(modelo["pesos"], FACTORES), key=lambda p: -abs(p[0]))[:cantidad]
    return [
        {"factor": NOMBRES_FACTORES[f], "efecto": "Aumenta el riesgo" if w > 0 else "Reduce el riesgo"}
        for w, f in orden
    ]