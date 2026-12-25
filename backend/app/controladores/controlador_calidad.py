import unicodedata
from datetime import date, datetime, timedelta
from math import asin, cos, floor, radians, sin, sqrt

from app.persistencia.calidad_dao import CalidadDao

DISTANCIA_MAXIMA_KM = 50
DIAS_SIN_VERIFICAR = 30
MAX_EJEMPLOS = 5
PESOS = {"Alta": 3, "Media": 2, "Baja": 1}


def distancia_km(lat1, lng1, lat2, lng2):
    lat1, lng1, lat2, lng2 = map(radians, (float(lat1), float(lng1), float(lat2), float(lng2)))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(a))


def normalizar(texto):
    sin_tildes = unicodedata.normalize("NFD", texto or "").encode("ascii", "ignore").decode("ascii")
    return " ".join(sin_tildes.lower().split())


def fecha(dia):
    return dia.strftime("%d/%m/%Y") if dia else "sin fecha"


def calificar(puntaje):
    if puntaje >= 90:
        return "Muy buena"
    if puntaje >= 75:
        return "Buena"
    if puntaje >= 50:
        return "Regular"
    return "Mala"


def chequeo(clave, titulo, severidad, afectados, total, unidad, ejemplos, accion):
    return {
        "clave": clave,
        "titulo": titulo,
        "severidad": severidad,
        "afectados": afectados,
        "total": total,
        "unidad": unidad,
        "ejemplos": ejemplos[:MAX_EJEMPLOS],
        "accion": accion if afectados else None,
    }


class ControladorCalidad:

    def __init__(self):
        self.dao = CalidadDao()

    def revisar(self, hoy=None):
        hoy = hoy or date.today()
        d = self.dao.datos(hoy, datetime.combine(hoy - timedelta(days=DIAS_SIN_VERIFICAR), datetime.min.time()))
        lugares = d["lugares"]

        lejos = []
        for l in lugares:
            km = distancia_km(l["latitud"], l["longitud"], l["latitud_centro"], l["longitud_centro"])
            if km > DISTANCIA_MAXIMA_KM:
                lejos.append((km, f"{l['nombre']}: a {round(km)} km del centro de {l['nombre_ciudad']}"))
        lejos.sort(reverse=True)

        grupos = {}
        for l in lugares:
            grupos.setdefault((l["id_ciudad"], normalizar(l["nombre"])), []).append(l)
        repetidos = sorted((g for g in grupos.values() if len(g) > 1), key=lambda g: (-len(g), g[0]["nombre"]))
        sobrantes = sum(len(g) - 1 for g in repetidos)

        chequeos = [
            chequeo("suscripciones", "Suscripciones activas ya vencidas", "Alta",
                    len(d["suscripciones_vencidas"]), d["suscripciones_activas"], "suscripciones activas",
                    [f"{s['nombre_completo']}: venció el {fecha(s['fecha_vencimiento'])}" for s in d["suscripciones_vencidas"]],
                    "Revisar el proceso de renovación: estas suscripciones siguen dando beneficios Premium."),
            chequeo("promociones", "Promociones activas ya vencidas", "Alta",
                    len(d["promociones_vencidas"]), d["promociones_activas"], "promociones activas",
                    [f"{p['titulo_promo']} ({p['razon_social']}): terminó el {fecha(p['fecha_fin'])}" for p in d["promociones_vencidas"]],
                    "Las tareas automáticas deberían finalizarlas; revisar que el backend esté corriendo."),
            chequeo("lejanos", "Lugares lejos de su ciudad", "Media",
                    len(lejos), len(lugares), "lugares", [texto for _, texto in lejos],
                    f"Revisar las coordenadas: están a más de {DISTANCIA_MAXIMA_KM} km del centro y pueden romper los recorridos."),
            chequeo("duplicados", "Lugares repetidos", "Media",
                    sobrantes, len(lugares), "lugares",
                    [f"{g[0]['nombre']} aparece {len(g)} veces en {g[0]['nombre_ciudad']}" for g in repetidos],
                    "Unificar los lugares repetidos para que no se sugieran dos veces en un itinerario."),
            chequeo("horarios", "Comercios sin horarios", "Baja",
                    len(d["comercios_sin_horario"]), d["comercios"], "comercios aliados", d["comercios_sin_horario"],
                    "Pedirles que carguen sus horarios: sin ellos el motor no sabe cuándo sugerirlos."),
            chequeo("dias_vacios", "Días de viaje sin actividades", "Baja",
                    len(d["dias_vacios"]), d["dias_futuros"], "días de viajes próximos",
                    [f"Día {x['dia']} en {x['nombre_ciudad']} ({fecha(x['fecha'])})" for x in d["dias_vacios"]],
                    "Puede ser a propósito, pero conviene avisar al viajero que tiene días libres."),
            chequeo("verificacion", "Cuentas sin verificar hace más de un mes", "Baja",
                    len(d["sin_verificar"]), d["usuarios"], "usuarios",
                    [f"{u['nombre_completo']}: el enlace venció el {fecha(u['vencimiento_token'])}" for u in d["sin_verificar"]],
                    "Son registros abandonados: no afectan al sistema, pero inflan las estadísticas de usuarios."),
        ]
        peso_total = sum(PESOS[c["severidad"]] for c in chequeos)
        puntaje = floor(100 * sum(
            PESOS[c["severidad"]] * (1 - (c["afectados"] / c["total"] if c["total"] else 0)) for c in chequeos
        ) / peso_total)
        con_problemas = [c for c in chequeos if c["afectados"]]
        if con_problemas:
            puntaje = min(puntaje, 99)
        return {
            "puntaje": puntaje,
            "calificacion": calificar(puntaje),
            "revisado": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "problemas": len(con_problemas),
            "importantes": sum(1 for c in con_problemas if c["severidad"] == "Alta"),
            "chequeos": sorted(chequeos, key=lambda c: (c["afectados"] == 0, -PESOS[c["severidad"]])),
        }

    def avisar(self, ahora):
        resultado = self.revisar(ahora.date())
        importantes = [c for c in resultado["chequeos"] if c["afectados"] and c["severidad"] == "Alta"]
        if not importantes:
            return {"avisos_de_calidad": 0}
        detalle = "; ".join(f"{c['titulo']}: {c['afectados']}" for c in importantes)
        inicio = datetime.combine(ahora.date(), datetime.min.time())
        enviados = self.dao.avisar_admins("Problemas en los datos", f"Calidad {resultado['puntaje']}/100: {detalle}.", ahora, inicio)
        return {"avisos_de_calidad": enviados}