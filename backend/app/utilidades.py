import math


def distancia_m(lat1, lon1, lat2, lon2):
    """Distancia en línea recta entre dos puntos del mapa, en metros (fórmula de haversine)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371000 * 2 * math.asin(math.sqrt(a))

FACTOR_CALLES = 1.3    
VELOCIDAD_A_PIE_KMH = 4.5


def estimar_traslado_a_pie(lat1, lon1, lat2, lon2):
    """Estimación sin API: (metros, segundos) caminando."""
    metros = distancia_m(lat1, lon1, lat2, lon2) * FACTOR_CALLES
    segundos = metros / 1000 / VELOCIDAD_A_PIE_KMH * 3600
    return int(metros), int(segundos)

CAMINABLE_M = 1500      
VELOCIDAD_VEHICULO_KMH = 20


def describir_traslado(metros, segundos_a_pie):
    """Cómo conviene ir de un lugar al siguiente."""
    if metros <= CAMINABLE_M:
        return {"modo": "A pie", "minutos": max(1, round(segundos_a_pie / 60)),
                "km": round(metros / 1000, 1)}
    minutos = metros / 1000 / VELOCIDAD_VEHICULO_KMH * 60
    return {"modo": "Auto, taxi o colectivo", "minutos": max(5, round(minutos)),
            "km": round(metros / 1000, 1)}