from datetime import datetime, timedelta

from app import monitoreo
from app.persistencia.servicios_dao import ServiciosDao

DIAS_HISTORIAL = 7
MINIMO_LLAMADAS = 3
EXITO_MINIMO = 80
ULTIMAS_REVISADAS = 3
LIMITE_LENTO_MS = {"Inteligencia artificial": 25000, "Correo": 8000}
LIMITE_LENTO_GENERAL_MS = 4000
ORDEN_ESTADOS = {"Con fallas": 0, "Lento": 1, "Operativo": 2, "Sin datos": 3}


def percentil(valores, p):
    if not valores:
        return None
    return valores[min(len(valores) - 1, int(round((len(valores) - 1) * p)))]


def segundos(ms):
    if ms is None:
        return None
    return round(ms / 1000, 1)


def calcular_estado(llamadas, exito, ultimas, p95, limite):
    if llamadas == 0 and not ultimas:
        return "Sin datos"
    recientes = ultimas[:ULTIMAS_REVISADAS]
    if len(recientes) == ULTIMAS_REVISADAS and not any(f["exitosa"] for f in recientes):
        return "Con fallas"
    if llamadas >= MINIMO_LLAMADAS and exito < EXITO_MINIMO:
        return "Con fallas"
    if p95 is not None and p95 > limite:
        return "Lento"
    if llamadas == 0:
        return "Sin datos"
    return "Operativo"


class ControladorServicios:

    def __init__(self):
        self.dao = ServiciosDao()

    def estado(self, ahora=None):
        monitoreo.volcar()
        ahora = ahora or datetime.now()
        desde = ahora - timedelta(hours=24)
        resumen = self.dao.resumen(desde)
        duraciones = self.dao.duraciones(desde)
        ultimas = self.dao.ultimas(ULTIMAS_REVISADAS)
        fallas = self.dao.ultima_falla()
        primer_dia = ahora.date() - timedelta(days=DIAS_HISTORIAL - 1)
        dias = [primer_dia + timedelta(days=i) for i in range(DIAS_HISTORIAL)]
        historial = {}
        for f in self.dao.por_dia(datetime.combine(primer_dia, datetime.min.time())):
            historial.setdefault(f["servicio"], {})[f["dia"]] = (int(f["llamadas"]), int(f["fallas"] or 0))

        servicios = []
        for nombre, proveedor in monitoreo.PROVEEDORES.items():
            r = resumen.get(nombre)
            llamadas = int(r["llamadas"]) if r else 0
            con_falla = int(r["fallas"] or 0) if r else 0
            exito = round((llamadas - con_falla) * 100 / llamadas) if llamadas else None
            lista = duraciones.get(nombre, [])
            p95 = percentil(lista, 0.95)
            limite = LIMITE_LENTO_MS.get(nombre, LIMITE_LENTO_GENERAL_MS)
            falla = fallas.get(nombre)
            servicios.append({
                "servicio": nombre,
                "proveedor": proveedor,
                "estado": calcular_estado(llamadas, exito if exito is not None else 100, ultimas.get(nombre, []), p95, limite),
                "llamadas": llamadas,
                "fallas": con_falla,
                "exito": exito,
                "promedio_s": segundos(float(r["promedio"])) if r and r["promedio"] is not None else None,
                "p95_s": segundos(p95),
                "limite_s": segundos(limite),
                "historial": [
                    {"dia": d.strftime("%d/%m"), "llamadas": historial.get(nombre, {}).get(d, (0, 0))[0],
                     "fallas": historial.get(nombre, {}).get(d, (0, 0))[1]}
                    for d in dias
                ],
                "ultima_falla": {"fecha": falla["fecha_hora"].strftime("%d/%m %H:%M"), "detalle": falla["detalle"]} if falla else None,
            })
        servicios.sort(key=lambda s: (ORDEN_ESTADOS[s["estado"]], s["servicio"]))
        total = sum(s["llamadas"] for s in servicios)
        total_fallas = sum(s["fallas"] for s in servicios)
        return {
            "actualizado": ahora.strftime("%d/%m/%Y %H:%M"),
            "operativos": sum(1 for s in servicios if s["estado"] == "Operativo"),
            "con_problemas": sum(1 for s in servicios if s["estado"] in ("Con fallas", "Lento")),
            "total_servicios": len(servicios),
            "llamadas": total,
            "exito": round((total - total_fallas) * 100 / total) if total else None,
            "servicios": servicios,
        }

    def avisar(self, ahora):
        enviados = 0
        for s in self.estado(ahora)["servicios"]:
            if s["estado"] != "Con fallas":
                continue
            detalle = s["ultima_falla"]["detalle"] if s["ultima_falla"] else "sin detalle"
            mensaje = f"{s['proveedor']} está fallando ({s['exito'] if s['exito'] is not None else 0}% de éxito en 24 h). Último error: {detalle}."
            enviados += self.dao.avisar_admins(s["servicio"], f"Falla en {s['servicio'].lower()}", mensaje, ahora)
        return {"avisos_de_servicios": enviados}