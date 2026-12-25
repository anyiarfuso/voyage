import hashlib
import re
import unicodedata

from app import config
from app.excel import armar_libro

DINERO = '"US$" #,##0.00'
ENTERO = "#,##0"
PORCENTAJE = '0"%"'
COORDENADA = "0.000000"
FECHA = "dd/mm/yyyy"
FECHA_HORA = "dd/mm/yyyy hh:mm"
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
FRANJAS = [("Mañana", 6, 12), ("Mediodía", 12, 16), ("Tarde", 16, 20), ("Noche", 20, 24), ("Madrugada", 0, 6)]
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def para_archivo(texto):
    simple = unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", simple).strip("-") or "ciudad"


def mes(clave):
    anio, numero = clave.split("-")
    return f"{MESES[int(numero) - 1]} {anio}"


def anonimo(prefijo, identificador):
    resumen = hashlib.sha256(f"{config.SESION_CLAVE}:{prefijo}:{identificador}".encode()).hexdigest()
    return f"{prefijo} {resumen[:6].upper()}"


def franja(hora):
    return next(nombre for nombre, desde, hasta in FRANJAS if desde <= hora < hasta)


def datos_canjes(canjes, con_comercio):
    encabezados = ["Fecha y hora", "Día de la semana", "Franja horaria"] + (["Comercio"] if con_comercio else []) + \
        ["Promoción", "Estado", "Viajero"]
    filas = [[c["fecha"], DIAS[c["fecha"].weekday()], franja(c["fecha"].hour)] + ([c["comercio"]] if con_comercio else []) +
             [c["promocion"], c["estado"], anonimo("Viajero", c["id_usuario"])] for c in canjes]
    return {"titulo": "Datos - Canjes", "tabla": "Canjes", "encabezados": encabezados, "filas": filas,
            "formatos": {1: FECHA_HORA}, "descripcion": "Cada canje del período, con día, franja y viajero anónimo"}


def variacion(valor):
    if valor is None:
        return "Sin datos para comparar"
    return f"{'+' if valor > 0 else ''}{valor}% vs. el período anterior"


def panel_admin(datos, generado, pagos=(), canjes=()):
    ingresos = datos["ingresos_periodo"]
    proy = datos.get("proyeccion")
    tarjetas = [(i["titulo"], i["valor"], i["detalle"], ENTERO) for i in datos["indicadores"]]
    tarjetas.append(("Ingresos del período", ingresos["total"], variacion(ingresos["variacion"]), DINERO))
    if proy:
        tarjetas.append((f"Proyección {proy['mes_largo']}", proy["valor"],
                         f"Entre US$ {proy['minimo']:,.0f} y US$ {proy['maximo']:,.0f} (regresión lineal)", DINERO))
    hojas = [
        {"titulo": "Ingresos por mes", "subtitulo": "Ingresos de los últimos 6 meses por fuente, en dólares",
         "encabezados": ["Mes", "Suscripciones", "Comercios", "Publicidad", "Total"],
         "filas": [[mes(m["clave"]), m["suscripciones"], m["comercios"], m["publicidad"],
                    round(m["suscripciones"] + m["comercios"] + m["publicidad"], 2)] for m in datos["ingresos"]],
         "formatos": {2: DINERO, 3: DINERO, 4: DINERO, 5: DINERO}, "totales": [2, 3, 4, 5],
         "grafico": {"tipo": "barras", "titulo": "Ingresos por mes", "columnas": [2, 3, 4], "apilado": True}},
        {"titulo": "Planes vendidos", "subtitulo": "Planes contratados en el período",
         "encabezados": ["Plan", "Cantidad", "Total"],
         "filas": [[p["nombre"], p["cantidad"], p["total"]] for p in datos["planes_vendidos"]],
         "formatos": {2: ENTERO, 3: DINERO}, "totales": [2, 3],
         "grafico": {"tipo": "barras", "titulo": "Planes vendidos", "columnas": [2]}},
        {"titulo": "Comercios con más canjes", "subtitulo": "Los comercios aliados con más códigos utilizados",
         "encabezados": ["Comercio", "Canjes"],
         "filas": [[c["nombre"], c["cantidad"]] for c in datos["comercios_top"]], "formatos": {2: ENTERO}},
        {"titulo": "Destinos más elegidos", "subtitulo": "Ciudades con más itinerarios en el período",
         "encabezados": ["Destino", "Viajes"],
         "filas": [[d["nombre"], d["cantidad"]] for d in datos["destinos_top"]], "formatos": {2: ENTERO},
         "grafico": {"tipo": "barras", "titulo": "Destinos más elegidos", "columnas": [2]}},
        {"titulo": "Para revisar", "subtitulo": "Pendientes y alertas del panel",
         "encabezados": ["Tema", "Detalle", "Cantidad"],
         "filas": [[f["titulo"], f["detalle"], f["cantidad"]] for f in datos["para_revisar"]],
         "formatos": {3: ENTERO}, "anchos": {2: 55}},
    ]
    perfiles = datos.get("perfiles") or {}
    if perfiles.get("segmentos"):
        hojas.append({
            "titulo": "Perfiles de viajeros", "subtitulo": "Agrupados con k-means según intereses, presupuesto, ritmo y viajes grupales",
            "encabezados": ["Perfil", "Viajeros", "Porcentaje", "Premium", "Rasgos"],
            "filas": [[s["nombre"], s["cantidad"], s["porcentaje"], s["premium"], ", ".join(s["rasgos"])] for s in perfiles["segmentos"]],
            "formatos": {2: ENTERO, 3: PORCENTAJE, 4: PORCENTAJE}, "anchos": {5: 50},
            "grafico": {"tipo": "barras", "titulo": "Viajeros por perfil", "columnas": [2]},
        })
    detalle = [
        {"titulo": "Datos - Pagos", "tabla": "Pagos", "encabezados": ["Fecha y hora", "Tipo", "Concepto", "Importe", "Estado"],
         "filas": [[p["fecha"], p["tipo"], p["concepto"], float(p["importe"]), p["estado"]] for p in pagos],
         "formatos": {1: FECHA_HORA, 4: DINERO}, "descripcion": "Cada pago del período: suscripciones, planes comerciales y publicidad"},
        datos_canjes(canjes, True),
    ]
    return armar_libro("Panel general del administrador", datos["texto_periodo"], generado, tarjetas, hojas, datos=detalle), \
        f"panel-voyage-{datos['desde']}_a_{datos['hasta']}.xlsx"


def metricas_comercio(datos, generado, canjes=()):
    r = datos["resumen"]
    tendencia = datos["tendencia"]
    proy = tendencia.get("proyeccion")
    tarjetas = [
        ("Canjes", r["canjes"], variacion(r["variacion"]), ENTERO),
        ("Clientes distintos", r["clientes"], "Viajeros que usaron al menos un cupón", ENTERO),
        ("Promociones activas", r["promos_activas"], "Publicadas hoy", ENTERO),
    ]
    if r.get("estrella"):
        tarjetas.append(("Promoción estrella", r["estrella"]["titulo"], f"{r['estrella']['canjes']} canjes", None))
    if proy:
        tarjetas.append((f"Proyección {proy['mes_largo']}", proy["valor"], "Canjes estimados (regresión lineal)", ENTERO))
    horas = datos["horas_pico"]
    hojas = [
        {"titulo": "Canjes por mes", "subtitulo": "Códigos utilizados por mes",
         "encabezados": ["Mes", "Canjes"],
         "filas": [[mes(m["clave"]), m["canjes"]] for m in tendencia["meses"]], "formatos": {2: ENTERO}, "totales": [2],
         "grafico": {"tipo": "lineas", "titulo": "Canjes por mes", "columnas": [2]}},
        {"titulo": "Horas pico", "subtitulo": "Canjes por día y franja horaria: cuanto más oscuro, más movimiento",
         "encabezados": ["Día"] + horas["franjas"] + ["Total"],
         "filas": [[dia] + fila + [sum(fila)] for dia, fila in zip(horas["dias"], horas["matriz"])],
         "totales": list(range(2, len(horas["franjas"]) + 3)), "mapa_calor": True},
    ]
    perfiles = datos.get("perfiles") or {}
    if perfiles.get("segmentos"):
        hojas.append({
            "titulo": "Perfiles de clientes", "subtitulo": perfiles.get("sugerencia") or "Clientes agrupados por sus intereses",
            "encabezados": ["Perfil", "Clientes", "Canjes", "Porcentaje"],
            "filas": [[s["nombre"], s["clientes"], s["canjes"], s["porcentaje"]] for s in perfiles["segmentos"]],
            "formatos": {2: ENTERO, 3: ENTERO, 4: PORCENTAJE},
            "grafico": {"tipo": "barras", "titulo": "Clientes por perfil", "columnas": [2]},
        })
    detalle = [datos_canjes(canjes, False)]
    return armar_libro(f"Métricas de {datos['nombre_local']}", datos["texto_periodo"], generado, tarjetas, hojas,
                       datos=detalle), \
        f"metricas-voyage-{datos['desde']}_a_{datos['hasta']}.xlsx"


def mapa_actividad(datos, generado, visitas=()):
    ciudad = datos["ciudad"]
    ind = datos["indicadores"]
    tarjetas = [
        ("Visitas planificadas", ind["actividades"], "Actividades de itinerarios no cancelados", ENTERO),
        ("Canjes", ind["canjes"], "Códigos de promociones utilizados", ENTERO),
        ("Comercios aliados", ind["comercios"], f"Aprobados en {ciudad['nombre']}", ENTERO),
        ("Cobertura", f"{ind['cobertura']}%" if ind["cobertura"] is not None else "Sin datos",
         "De las visitas, en zonas con comercio aliado", None),
    ]
    hojas = [
        {"titulo": "Zonas más activas", "subtitulo": "Cuadrados de unos 500 metros con más actividad",
         "encabezados": ["Zona", "Visitas planificadas", "Canjes", "Comercios aliados", "Lugares"],
         "filas": [[z["nombre"], z["actividades"], z["canjes"], z["comercios"], z["lugares"]] for z in datos["zonas"]],
         "grafico": {"tipo": "barras", "titulo": "Actividad por zona", "columnas": [2, 3]}},
        {"titulo": "Oportunidades", "subtitulo": "Zonas con muchas visitas y sin comercios aliados",
         "encabezados": ["Zona", "Visitas planificadas", "Detalle"],
         "filas": [[o["nombre"], o["actividades"], o["detalle"]] for o in datos["oportunidades"]], "anchos": {3: 55}},
        {"titulo": "Comercios aliados", "subtitulo": f"Comercios aprobados en {ciudad['nombre']}",
         "encabezados": ["Comercio", "Latitud", "Longitud"],
         "filas": [[c["nombre"], c["lat"], c["lng"]] for c in datos["comercios"]],
         "formatos": {2: COORDENADA, 3: COORDENADA}},
        {"titulo": "Ciudades", "subtitulo": "Actividad de cada ciudad en el período",
         "encabezados": ["Ciudad", "Visitas planificadas", "Canjes"],
         "filas": [[c["nombre"], c["actividades"], c["canjes"]] for c in datos["ciudades"]], "totales": [2, 3]},
    ]
    detalle = [
        {"titulo": "Datos - Lugares", "tabla": "Lugares", "encabezados": ["Lugar", "Latitud", "Longitud", "Visitas planificadas", "Canjes"],
         "filas": [[p["nombre"], p["lat"], p["lng"], p["actividades"], p["canjes"]] for p in datos["puntos"]],
         "formatos": {2: COORDENADA, 3: COORDENADA}, "descripcion": "Cada lugar con actividad y sus coordenadas, listo para un mapa"},
        {"titulo": "Datos - Visitas", "tabla": "Visitas", "encabezados": ["Fecha", "Lugar", "Latitud", "Longitud", "Viaje", "Estado"],
         "filas": [[v["fecha"], v["lugar"], float(v["latitud"]), float(v["longitud"]), anonimo("Viaje", v["id_itinerario"]), v["estado"]]
                   for v in visitas],
         "formatos": {1: FECHA, 3: COORDENADA, 4: COORDENADA}, "descripcion": "Cada visita planificada, con fecha y viaje anónimo"},
    ]
    return armar_libro(f"Mapa de actividad: {ciudad['nombre']}", datos["texto_periodo"], generado, tarjetas, hojas,
                       datos=detalle), \
        f"mapa-voyage-{para_archivo(ciudad['nombre'])}.xlsx"