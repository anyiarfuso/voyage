from datetime import timedelta
from math import sqrt

DIAS_BASE = 28
MINIMO_CANJES = 5
UMBRAL_Z = 3
MINIMO_REPORTES = 2
FACTOR_REPORTES = 3


def numero(valor):
    return f"{round(valor, 1):g}".replace(".", ",")


def media_y_desvio(valores):
    media = sum(valores) / len(valores)
    return media, sqrt(sum((v - media) ** 2 for v in valores) / len(valores))


def picos_de_canjes(diarios, hoy):
    por_promo = {}
    for fila in diarios:
        clave = (fila["cuit"], fila["id_promocion"])
        por_promo.setdefault(clave, {"datos": fila, "dias": {}})["dias"][fila["dia"]] = fila["cantidad"]
    resultado = []
    for (cuit, id_promocion), promo in por_promo.items():
        mejor = None
        for atras in (0, 1):
            dia = hoy - timedelta(days=atras)
            base = [promo["dias"].get(dia - timedelta(days=d), 0) for d in range(1, DIAS_BASE + 1)]
            media, desvio = media_y_desvio(base)
            valor = promo["dias"].get(dia, 0)
            z = (valor - media) / max(desvio, 1)
            if valor >= MINIMO_CANJES and z >= UMBRAL_Z and (mejor is None or z > mejor["z"]):
                mejor = {"dia": dia, "valor": valor, "media": media, "z": z}
        if mejor:
            datos = promo["datos"]
            cuando = "hoy" if mejor["dia"] == hoy else "ayer"
            resultado.append({
                "tipo": "anomalia",
                "titulo": "Pico de canjes inusual",
                "anomalia": "canjes",
                "detalle": f"{datos['titulo_promo']} · {datos['razon_social']} · {mejor['valor']} canjes {cuando}, "
                           f"lo habitual es {numero(mejor['media'])} por día",
                "cantidad": mejor["valor"],
                "z": round(mejor["z"], 1),
                "destino": f"promocion:{cuit}:{id_promocion}",
            })
    return resultado


def aumento_de_reportes(reportes):
    resultado = []
    for fila in reportes:
        habitual = fila["anteriores"] / 4
        if fila["semana"] >= MINIMO_REPORTES and fila["semana"] >= FACTOR_REPORTES * max(habitual, 0.5):
            resultado.append({
                "tipo": "anomalia",
                "titulo": "Aumento de reportes",
                "anomalia": "reportes",
                "detalle": f"{fila['titulo_promo']} · {fila['razon_social']} · {fila['semana']} reportes esta semana, "
                           f"lo habitual es {numero(habitual)}",
                "cantidad": fila["semana"],
                "z": None,
                "destino": f"promocion:{fila['cuit']}:{fila['id_promocion']}",
            })
    return resultado

def evaluar_dia(dias, dia):
    base = [dias.get(dia - timedelta(days=d), 0) for d in range(1, DIAS_BASE + 1)]
    media, desvio = media_y_desvio(base)
    valor = dias.get(dia, 0)
    return {"dia": dia, "valor": valor, "media": media, "desvio": desvio, "z": (valor - media) / max(desvio, 1)}


def detectar(diarios, reportes, hoy):
    return sorted(picos_de_canjes(diarios, hoy) + aumento_de_reportes(reportes), key=lambda a: -a["cantidad"])