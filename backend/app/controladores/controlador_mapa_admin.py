from datetime import date, datetime, timedelta
from math import floor

from app.persistencia.mapa_admin_dao import MapaAdminDao
from app import exportar_excel
from app.persistencia.detalle_dao import DetalleDao

PERIODOS = {"30": 30, "90": 90, "anio": 365, "todo": None}
TEXTO_PERIODO = {
    "30": "Últimos 30 días",
    "90": "Últimos 90 días",
    "anio": "Último año",
    "todo": "Desde el inicio",
}
CELDA_LAT = 0.005
CELDA_LNG = 0.006
MAX_ZONAS = 5
MAX_OPORTUNIDADES = 3
MINIMO_OPORTUNIDAD = 3


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


def celda(lat, lng):
    return floor(lat / CELDA_LAT), floor(lng / CELDA_LNG)


def plural(cantidad, singular, varios):
    return f"{cantidad} {singular if cantidad == 1 else varios}"


def armar_zonas(puntos, comercios):
    zonas = {}
    for p in puntos:
        z = zonas.setdefault(celda(p["lat"], p["lng"]), {"actividades": 0, "canjes": 0, "comercios": 0, "lugares": []})
        z["actividades"] += p["actividades"]
        z["canjes"] += p["canjes"]
        z["lugares"].append(p)
    for c in comercios:
        z = zonas.setdefault(celda(c["lat"], c["lng"]), {"actividades": 0, "canjes": 0, "comercios": 0, "lugares": []})
        z["comercios"] += 1
    resultado = []
    for z in zonas.values():
        if not z["lugares"]:
            continue
        peso = sum(l["actividades"] + l["canjes"] for l in z["lugares"]) or 1
        principal = max(z["lugares"], key=lambda l: (l["actividades"] + l["canjes"], l["nombre"]))
        resultado.append({
            "nombre": f"Zona {principal['nombre']}",
            "lat": round(sum(l["lat"] * (l["actividades"] + l["canjes"]) for l in z["lugares"]) / peso, 6),
            "lng": round(sum(l["lng"] * (l["actividades"] + l["canjes"]) for l in z["lugares"]) / peso, 6),
            "actividades": z["actividades"],
            "canjes": z["canjes"],
            "comercios": z["comercios"],
            "lugares": len(z["lugares"]),
        })
    return resultado


class ControladorMapaAdmin:

    def __init__(self):
        self.dao = MapaAdminDao()
        self.detalle = DetalleDao()

    def mapa(self, periodo, id_ciudad=None, hoy=None):
        if periodo not in PERIODOS:
            raise ErrorCasoDeUso("periodo", "El período no es válido")
        hoy = hoy or date.today()
        dias = PERIODOS[periodo]
        desde = hoy - timedelta(days=dias - 1) if dias else None

        ciudades = [
            {"id_ciudad": c["id_ciudad"], "nombre": c["nombre_ciudad"],
             "actividades": int(c["actividades"]), "canjes": int(c["canjes"])}
            for c in self.dao.ciudades(desde)
        ]
        con_datos = sorted((c for c in ciudades if c["actividades"] + c["canjes"] > 0),
                           key=lambda c: (-(c["actividades"] + c["canjes"]), c["nombre"]))
        respuesta = {
            "periodo": periodo,
            "texto_periodo": TEXTO_PERIODO[periodo],
            "desde": desde.isoformat() if desde else None,
            "ciudades": con_datos,
        }

        if id_ciudad is None:
            if not con_datos:
                return {**respuesta, "ciudad": None}
            id_ciudad = con_datos[0]["id_ciudad"]
        ciudad = self.dao.ciudad(id_ciudad)
        if ciudad is None:
            raise ErrorCasoDeUso("ciudad", "La ciudad no existe")
        if all(c["id_ciudad"] != id_ciudad for c in con_datos):
            respuesta["ciudades"] = con_datos + [{"id_ciudad": id_ciudad, "nombre": ciudad["nombre_ciudad"], "actividades": 0, "canjes": 0}]

        lugares = {}
        for fila, campo in [(f, "actividades") for f in self.dao.actividades_por_lugar(id_ciudad, desde)] + \
                           [(f, "canjes") for f in self.dao.canjes_por_lugar(id_ciudad, desde)]:
            lugar = lugares.setdefault(fila["id_poi"], {
                "id_poi": fila["id_poi"], "nombre": fila["nombre"],
                "lat": float(fila["latitud"]), "lng": float(fila["longitud"]),
                "actividades": 0, "canjes": 0,
            })
            lugar[campo] += int(fila["cantidad"])
        puntos = sorted(lugares.values(), key=lambda p: (-(p["actividades"] + p["canjes"]), p["nombre"]))

        comercios = [
            {"nombre": c["razon_social"], "id_poi": c["id_poi"], "lat": float(c["latitud"]), "lng": float(c["longitud"])}
            for c in self.dao.comercios(id_ciudad)
        ]
        zonas = armar_zonas(puntos, comercios)
        activas = sorted(zonas, key=lambda z: (-(z["actividades"] + z["canjes"]), z["nombre"]))[:MAX_ZONAS]
        oportunidades = sorted(
            (z for z in zonas if z["comercios"] == 0 and z["actividades"] >= MINIMO_OPORTUNIDAD),
            key=lambda z: (-z["actividades"], z["nombre"]),
        )[:MAX_OPORTUNIDADES]
        for z in oportunidades:
            z["detalle"] = f"{plural(z['actividades'], 'visita planificada', 'visitas planificadas')} y ningún comercio aliado en la zona"

        total_actividades = sum(p["actividades"] for p in puntos)
        cubiertas = sum(z["actividades"] for z in zonas if z["comercios"] > 0)
        return {
            **respuesta,
            "ciudad": {
                "id_ciudad": ciudad["id_ciudad"], "nombre": ciudad["nombre_ciudad"],
                "lat": float(ciudad["latitud_centro"]), "lng": float(ciudad["longitud_centro"]),
            },
            "puntos": puntos,
            "comercios": comercios,
            "zonas": activas,
            "oportunidades": oportunidades,
            "indicadores": {
                "actividades": total_actividades,
                "canjes": sum(p["canjes"] for p in puntos),
                "comercios": len(comercios),
                "cobertura": round(cubiertas * 100 / total_actividades) if total_actividades else None,
            },
        }
    def excel(self, periodo, id_ciudad=None):
        datos = self.mapa(periodo, id_ciudad)
        if datos["ciudad"] is None:
            raise ErrorCasoDeUso("sin_datos", "No hay actividad para exportar en este período")
        visitas = self.detalle.visitas(datos["ciudad"]["id_ciudad"], datos["desde"])
        return exportar_excel.mapa_actividad(datos, datetime.now().strftime("%d/%m/%Y %H:%M"), visitas)