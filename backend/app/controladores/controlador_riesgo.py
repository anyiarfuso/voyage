from datetime import date, timedelta

from app import churn
from app.persistencia.riesgo_dao import RiesgoDao

DIAS_OBSERVACION = 7
TOLERANCIA_ANTES = 15
TOLERANCIA_DESPUES = 7
VENTANA_CANJES = 90
VENTANA_CONSULTAS = 90
VENTANA_VIAJES = 180
HORIZONTE_VIAJES = 60
TOPE_INACTIVIDAD = 120
TOPE_ANTIGUEDAD = 24
TOPE_RENOVACIONES = 10
MAX_LISTA = 8


def contar(fechas, desde, hasta):
    return sum(1 for f in fechas if desde <= f <= hasta)


def caracteristicas(eventos, anteriores, suscripcion, corte):
    canjes = eventos.get("canjes", [])
    viajes = eventos.get("viajes", [])
    consultas = eventos.get("consultas", [])
    pasadas = [f for tipo in ("canjes", "votos", "gastos", "consultas", "viajes") for f in eventos.get(tipo, []) if f <= corte]
    ultima = max(pasadas + [suscripcion["fecha_inicio"]])
    primera = anteriores[0]["fecha_inicio"] if anteriores else suscripcion["fecha_inicio"]
    return {
        "inactividad": min(TOPE_INACTIVIDAD, max(0, (corte - ultima).days)),
        "sin_viaje_proximo": 0 if contar(viajes, corte + timedelta(days=1), corte + timedelta(days=HORIZONTE_VIAJES)) else 1,
        "viajes": contar(viajes, corte - timedelta(days=VENTANA_VIAJES), corte + timedelta(days=HORIZONTE_VIAJES)),
        "canjes": contar(canjes, corte - timedelta(days=VENTANA_CANJES), corte),
        "antiguedad": min(TOPE_ANTIGUEDAD, round(max(0, (corte - primera).days) / 30, 1)),
        "renovaciones": min(TOPE_RENOVACIONES, len(anteriores)),
        "consultas": contar(consultas, corte - timedelta(days=VENTANA_CONSULTAS), corte),
    }


def renovo(suscripcion, todas):
    desde = suscripcion["fecha_vencimiento"] - timedelta(days=TOLERANCIA_ANTES)
    hasta = suscripcion["fecha_vencimiento"] + timedelta(days=TOLERANCIA_DESPUES)
    return any(
        s["id_suscripcion"] != suscripcion["id_suscripcion"] and desde <= s["fecha_inicio"] <= hasta
        and s["fecha_inicio"] > suscripcion["fecha_inicio"]
        for s in todas
    )


class ControladorRiesgo:

    def __init__(self):
        self.dao = RiesgoDao()

    def riesgo(self, hoy=None):
        hoy = hoy or date.today()
        por_usuario = {}
        for s in self.dao.suscripciones():
            por_usuario.setdefault(s["id_usuario"], []).append(s)
        eventos = self.dao.eventos()

        entrenamiento, actuales = [], []
        for id_usuario, suscripciones in por_usuario.items():
            eventos_usuario = eventos.get(id_usuario, {})
            for i, s in enumerate(suscripciones):
                anteriores = suscripciones[:i]
                if s["fecha_vencimiento"] < hoy - timedelta(days=TOLERANCIA_DESPUES):
                    corte = s["fecha_vencimiento"] - timedelta(days=DIAS_OBSERVACION)
                    fila = caracteristicas(eventos_usuario, anteriores, s, corte)
                    fila["abandono"] = not renovo(s, suscripciones)
                    entrenamiento.append(fila)
            vigentes = [s for s in suscripciones
                        if s["estado_suscripcion"] in ("Activa", "Cancelada") and s["fecha_inicio"] <= hoy <= s["fecha_vencimiento"]]
            if vigentes:
                s = vigentes[-1]
                anteriores = [a for a in suscripciones if a["fecha_inicio"] < s["fecha_inicio"]]
                actuales.append((s, caracteristicas(eventos_usuario, anteriores, s, hoy)))

        canceladas = sorted(
            ({"nombre": s["nombre_completo"], "plan": s["plan"], "vence_en": (s["fecha_vencimiento"] - hoy).days}
             for s, _ in actuales if s["estado_suscripcion"] == "Cancelada"),
            key=lambda c: (c["vence_en"], c["nombre"]),
        )
        activas = [(s, f) for s, f in actuales if s["estado_suscripcion"] == "Activa"]
        abandonos = sum(1 for f in entrenamiento if f["abandono"])
        respuesta = {
            "entrenadas": len(entrenamiento),
            "minimo": churn.MINIMO_ENTRENAMIENTO,
            "tasa_abandono": round(abandonos * 100 / len(entrenamiento)) if entrenamiento else None,
            "canceladas": canceladas,
            "activas": len(activas),
        }
        if not churn.puede_entrenar(entrenamiento):
            return {**respuesta, "listo": False,
                    "resumen": {"alto": 0, "medio": 0, "bajo": 0, "cancelaron": len(canceladas)}, "suscriptores": []}

        modelo = churn.entrenar(entrenamiento)
        suscriptores = []
        for s, fila in activas:
            p = churn.probabilidad(modelo, fila)
            suscriptores.append({
                "nombre": s["nombre_completo"],
                "plan": s["plan"],
                "vence_en": (s["fecha_vencimiento"] - hoy).days,
                "probabilidad": round(p * 100),
                "nivel": churn.nivel(p),
                "motivos": churn.explicar(modelo, fila),
            })
        suscriptores.sort(key=lambda x: (-x["probabilidad"], x["vence_en"], x["nombre"]))
        resumen = {n.lower(): sum(1 for x in suscriptores if x["nivel"] == n) for n in ("Alto", "Medio", "Bajo")}
        return {
            **respuesta,
            "listo": True,
            "precision": churn.validar(entrenamiento),
            "factores": churn.importancia(modelo),
            "resumen": {**resumen, "cancelaron": len(canceladas)},
            "suscriptores": [x for x in suscriptores if x["nivel"] != "Bajo"][:MAX_LISTA],
        }