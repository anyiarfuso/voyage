from datetime import date, datetime, time, timedelta
from math import sqrt
from app import anomalias, perfiles
from app.controladores.controlador_calidad import ControladorCalidad
from app.controladores.controlador_respaldos import ControladorRespaldos
from app.controladores.controlador_riesgo import ControladorRiesgo
from app.controladores.controlador_servicios import ControladorServicios
from app.pdf_informe_admin import generar_informe
from app.persistencia.panel_admin_dao import PanelAdminDao
from app import exportar_excel
from app.persistencia.detalle_dao import DetalleDao

PERIODOS = ("hoy", "semana", "mes", "rango")
MAX_DIAS_RANGO = 366
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
MESES_LARGOS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
                "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
TEXTO_PERIODO = {"hoy": "hoy", "semana": "esta semana", "mes": "este mes", "rango": "en el período"}
ANTERIOR = {"hoy": "ayer", "semana": "la semana anterior", "mes": "el mes anterior", "rango": "período anterior"}
COMPARACION = {**ANTERIOR, "mes": "los mismos días del mes anterior"}
SERIES = ("suscripciones", "comercios", "publicidad")


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


def restar_meses(dia, meses):
    total = dia.year * 12 + dia.month - 1 - meses
    return date(total // 12, total % 12 + 1, 1)


def a_fecha(texto, nombre):
    try:
        return date.fromisoformat(texto or "")
    except ValueError:
        raise ErrorCasoDeUso("fechas", f"La fecha {nombre} no es válida")

DIAS_SERIE = 30


def lecturas_canjes(pico, hoy, por_hora, por_cliente):
    cuando = "Hoy" if pico["dia"] == hoy else "Ayer"
    habitual = anomalias.numero(pico["media"])
    lecturas = []
    if pico["media"]:
        lecturas.append(f"{cuando} hubo {pico['valor']} canjes: {anomalias.numero(pico['valor'] / pico['media'])} veces lo habitual "
                        f"({habitual} por día en los {anomalias.DIAS_BASE} días anteriores).")
    else:
        lecturas.append(f"{cuando} hubo {pico['valor']} canjes y en los {anomalias.DIAS_BASE} días anteriores no había ninguno.")
    if pico["z"] >= anomalias.UMBRAL_Z:
        lecturas.append(f"Está a {anomalias.numero(pico['z'])} desvíos del promedio; se marca como anomalía desde {anomalias.UMBRAL_Z}.")
    else:
        lecturas.append(f"Ya volvió a valores cercanos a lo normal ({anomalias.numero(pico['z'])} desvíos).")
    if por_cliente:
        mayor = max(por_cliente.values())
        if mayor >= 3 and mayor / pico["valor"] >= 0.3:
            lecturas.append(f"Un mismo viajero hizo {mayor} de los {pico['valor']} canjes: puede ser un uso indebido de la promoción.")
        else:
            lecturas.append(f"Los canjes vienen de {len(por_cliente)} viajeros distintos: parece interés real, por ejemplo una difusión que funcionó.")
        hora = max(range(24), key=lambda h: por_hora[h])
        parte = round(por_hora[hora] * 100 / pico["valor"])
        if parte >= 50 and pico["valor"] >= 4:
            lecturas.append(f"El {parte}% de los canjes fue entre las {hora:02d} y las {(hora + 1) % 24:02d} h.")
    return lecturas


def lecturas_reportes(semana, habitual, motivos):
    lecturas = [f"Esta semana llegaron {semana} {'reporte' if semana == 1 else 'reportes'}; lo habitual es "
                f"{anomalias.numero(habitual)} por semana."]
    if motivos:
        principal = motivos[0]
        lecturas.append(f"El motivo más repetido es “{principal['motivo']}” ({principal['cantidad']} de {semana}).")
    lecturas.append("Conviene revisar la promoción antes de que más viajeros la vean.")
    return lecturas
def texto_fecha(dia):
    return f"{dia.day} de {MESES_LARGOS[dia.month - 1]} de {dia.year}"


def texto_rango(desde, hasta):
    if desde == hasta:
        return texto_fecha(desde)
    if desde.year == hasta.year and desde.month == hasta.month:
        return f"{desde.day} al {texto_fecha(hasta)}"
    if desde.year == hasta.year:
        return f"{desde.day} de {MESES_LARGOS[desde.month - 1]} al {texto_fecha(hasta)}"
    return f"{texto_fecha(desde)} al {texto_fecha(hasta)}"


def variacion(actual, anterior):
    if not anterior:
        return None
    return round((actual - anterior) * 100 / anterior)


def proyectar(meses, totales, hoy):
    completos = [(m, t) for m, t in zip(meses, totales) if (m.year, m.month) < (hoy.year, hoy.month)]
    if len(completos) < 3 or sum(1 for _, t in completos if t > 0) < 2:
        return None
    n = len(completos)
    y = [t for _, t in completos]
    media_x, media_y = (n - 1) / 2, sum(y) / n
    sxx = sum((x - media_x) ** 2 for x in range(n))
    pendiente = sum((x - media_x) * (v - media_y) for x, v in enumerate(y)) / sxx
    origen = media_y - pendiente * media_x
    estimados = [origen + pendiente * x for x in range(n)]
    sse = sum((v - e) ** 2 for v, e in zip(y, estimados))
    sst = sum((v - media_y) ** 2 for v in y)
    error = sqrt(sse / (n - 2)) * sqrt(1 + 1 / n + (n - media_x) ** 2 / sxx) if n > 2 else 0
    valor = max(0.0, origen + pendiente * n)
    objetivo = restar_meses(completos[-1][0], -1)
    resultado = {
        "mes": MESES[objetivo.month - 1],
        "mes_largo": f"{MESES_LARGOS[objetivo.month - 1]} {objetivo.year}",
        "clave": objetivo.strftime("%Y-%m"),
        "valor": round(valor, 2),
        "minimo": round(max(0.0, valor - 2 * error), 2),
        "maximo": round(valor + 2 * error, 2),
        "tendencia": round(pendiente * 100 / media_y) if media_y else 0,
        "r2": round(1 - sse / sst, 2) if sst else 1.0,
        "meses_usados": n,
        "acumulado": None,
    }
    for m, t in zip(meses, totales):
        if m == objetivo:
            resultado["acumulado"] = round(t, 2)
            resultado["avance"] = round(t * 100 / valor) if valor else None
    return resultado


class ControladorPanelAdmin:

    def __init__(self):
        self.dao = PanelAdminDao()
        self.detalle = DetalleDao()

    def rango(self, periodo, ahora, desde=None, hasta=None):
        hoy = ahora.date()
        if periodo not in PERIODOS:
            raise ErrorCasoDeUso("periodo", "El período tiene que ser hoy, semana, mes o un rango de fechas")
        if periodo == "hoy":
            inicio, fin = hoy, hoy
        elif periodo == "semana":
            inicio, fin = hoy - timedelta(days=6), hoy
        elif periodo == "mes":
            inicio, fin = hoy.replace(day=1), hoy
        else:
            inicio, fin = a_fecha(desde, "desde"), a_fecha(hasta, "hasta")
            if inicio > fin:
                raise ErrorCasoDeUso("fechas", "La fecha desde tiene que ser anterior o igual a la fecha hasta")
            if fin > hoy:
                raise ErrorCasoDeUso("fechas", "La fecha hasta no puede ser posterior a hoy")
            if (fin - inicio).days + 1 > MAX_DIAS_RANGO:
                raise ErrorCasoDeUso("fechas", "El rango puede abarcar como máximo un año")
        return inicio, fin

    def meses_del_grafico(self, periodo, inicio, fin):
        if periodo == "rango":
            meses, actual = [], inicio.replace(day=1)
            while actual <= fin:
                meses.append(actual)
                actual = restar_meses(actual, -1)
            return meses
        return [restar_meses(fin, i) for i in range(5, -1, -1)]

    def calcular(self, periodo, desde=None, hasta=None, ahora=None):
        ahora = ahora or datetime.now()
        inicio, fin = self.rango(periodo, ahora, desde, hasta)
        dias = (fin - inicio).days + 1
        d_desde = datetime.combine(inicio, datetime.min.time())
        d_hasta = datetime.combine(fin + timedelta(days=1), datetime.min.time())
        d_anterior, d_anterior_hasta = d_desde - timedelta(days=dias), d_desde
        if periodo == "mes":
            d_anterior = datetime.combine(restar_meses(inicio, 1), datetime.min.time())
            d_anterior_hasta = min(d_anterior + timedelta(days=dias), d_desde)

        datos = self.dao.indicadores(d_desde, d_hasta, d_anterior, d_anterior_hasta, fin)
        usuarios = datos["usuarios"]
        texto = TEXTO_PERIODO[periodo]
        var_canjes = variacion(datos["canjes"], datos["canjes_anterior"])
        indicadores = [
            {"titulo": "Usuarios activos", "valor": usuarios, "detalle": f"+{datos['usuarios_nuevos']} {texto}"},
            {"titulo": "Suscriptores Premium", "valor": datos["premium"],
             "detalle": f"{round(datos['premium'] * 100 / usuarios) if usuarios else 0}% de los usuarios"},
            {"titulo": "Comercios activos", "valor": datos["comercios"], "detalle": f"+{datos['comercios_nuevos']} {texto}"},
            {"titulo": "Canjes", "valor": datos["canjes"],
             "detalle": f"{var_canjes:+d}% vs. {ANTERIOR[periodo]}" if var_canjes is not None else texto.capitalize()},
        ]

        meses = self.meses_del_grafico(periodo, inicio, fin)
        g_desde = d_desde if periodo == "rango" else datetime.combine(meses[0], datetime.min.time())
        por_mes = {m.strftime("%Y-%m"): dict.fromkeys(SERIES, 0.0) for m in meses}
        for fila in self.dao.ingresos(g_desde, d_hasta):
            if fila["mes"] in por_mes and fila["total"] is not None:
                por_mes[fila["mes"]][fila["origen"]] += float(fila["total"])
        varios_anios = meses[0].year != meses[-1].year
        ingresos = [{"mes": MESES[m.month - 1] + (f" {str(m.year)[2:]}" if varios_anios else ""), "clave": m.strftime("%Y-%m"),
                     **{k: round(v, 2) for k, v in por_mes[m.strftime("%Y-%m")].items()}} for m in meses]
        total_ultimo_mes = sum(ingresos[-1][s] for s in SERIES)
        proyeccion = proyectar(meses, [sum(i[s] for s in SERIES) for i in ingresos], ahora.date())

        del_periodo = dict.fromkeys(SERIES, 0.0)
        for fila in self.dao.ingresos(d_desde, d_hasta):
            del_periodo[fila["origen"]] += float(fila["total"] or 0)
        anterior = sum(float(f["total"] or 0) for f in self.dao.ingresos(d_anterior, d_anterior_hasta))
        total_periodo = sum(del_periodo.values())

        pendientes, reportadas = self.dao.para_revisar()
        para_revisar = [
            {"tipo": "altas", "titulo": "Altas comerciales", "detalle": "Pagadas, esperan aprobación",
             "cantidad": pendientes["altas"]},
            {"tipo": "locales", "titulo": "Locales para el mapa", "detalle": "Respuesta dentro de 48 h",
             "cantidad": pendientes["locales"]},
        ] + [
            {"tipo": "promocion", "titulo": f"Promoción con {r['reportes']} reportes",
             "detalle": f"{r['titulo_promo']} · {r['razon_social']}", "cantidad": r["reportes"],
             "destino": f"promocion:{r['cuit']}:{r['id_promocion']}"}
            for r in reportadas
        ] + self.anomalias(ahora)
        return {
            "periodo": periodo,
            "desde": inicio.isoformat(),
            "hasta": fin.isoformat(),
            "dias": dias,
            "mes_actual": f"{MESES_LARGOS[ahora.month - 1].capitalize()} {ahora.year}",
            "texto_periodo": texto_rango(inicio, fin),
            "indicadores": indicadores,
            "ingresos": ingresos,
            "total_mes": round(total_ultimo_mes, 2),
            "ingresos_periodo": {
                **{k: round(v, 2) for k, v in del_periodo.items()},
                "total": round(total_periodo, 2),
                "variacion": variacion(total_periodo, anterior),
                "anterior": COMPARACION[periodo],
            },
            "proyeccion": proyeccion,
            "planes_vendidos": [{"nombre": p["nombre"], "cantidad": p["cantidad"], "total": round(float(p["total"]), 2)}
                                for p in self.dao.planes_vendidos(d_desde, d_hasta)],
            "comercios_top": self.dao.comercios_con_mas_canjes(d_desde, d_hasta),
            "destinos_top": self.dao.destinos_mas_elegidos(d_desde, d_hasta),
            "actividad": {
                "promociones_activas": datos["promociones_activas"],
                "reportes": datos["reportes"],
                "consultas": datos["consultas"],
            },
            "para_revisar": para_revisar,
            "perfiles": perfiles.segmentar(*self.dao.datos_para_perfiles(ahora.date())),
        }
    def anomalias(self, ahora):
        hoy = ahora.date()
        inicio = datetime.combine(hoy - timedelta(days=anomalias.DIAS_BASE + 1), datetime.min.time())
        semana = datetime.combine(hoy - timedelta(days=6), datetime.min.time())
        reportes = self.dao.reportes_recientes(semana, semana - timedelta(days=anomalias.DIAS_BASE))
        return anomalias.detectar(self.dao.canjes_diarios(inicio), reportes, hoy)
    def detalle_anomalia(self, tipo, cuit, id_promocion, ahora=None):
        ahora = ahora or datetime.now()
        if tipo not in ("canjes", "reportes"):
            raise ErrorCasoDeUso("tipo", "El tipo de anomalía no es válido")
        promo = self.dao.promocion(cuit, id_promocion)
        if promo is None:
            raise ErrorCasoDeUso("promocion", "La promoción no existe")
        hoy = ahora.date()
        dias_serie = [hoy - timedelta(days=d) for d in range(DIAS_SERIE - 1, -1, -1)]
        desde = datetime.combine(hoy - timedelta(days=anomalias.DIAS_BASE + 1), time.min)
        respuesta = {
            "tipo": tipo,
            "promocion": {"titulo": promo["titulo_promo"], "comercio": promo["razon_social"], "estado": promo["estado"]},
        }
        if tipo == "canjes":
            canjes = self.dao.canjes_de_promocion(cuit, id_promocion, desde)
            por_dia = {}
            for k in canjes:
                por_dia[k["fecha"].date()] = por_dia.get(k["fecha"].date(), 0) + 1
            pico = max((anomalias.evaluar_dia(por_dia, hoy - timedelta(days=atras)) for atras in (0, 1)), key=lambda e: e["z"])
            del_pico = [k for k in canjes if k["fecha"].date() == pico["dia"]]
            por_hora = [0] * 24
            por_cliente = {}
            for k in del_pico:
                por_hora[k["fecha"].hour] += 1
                por_cliente[k["id_usuario"]] = por_cliente.get(k["id_usuario"], 0) + 1
            respuesta.update(self.serie(dias_serie, por_dia, pico))
            respuesta.update({
                "titulo": "Pico de canjes inusual",
                "unidad": "canjes",
                "por_hora": por_hora,
                "clientes": len(por_cliente),
                "max_por_cliente": max(por_cliente.values(), default=0),
                "lecturas": lecturas_canjes(pico, hoy, por_hora, por_cliente),
            })
            return respuesta
        reportes = self.dao.reportes_de_promocion(cuit, id_promocion, desde)
        por_dia = {}
        for r in reportes:
            por_dia[r["fecha"].date()] = por_dia.get(r["fecha"].date(), 0) + 1
        semana = hoy - timedelta(days=6)
        esta_semana = [r for r in reportes if r["fecha"].date() >= semana]
        anteriores = sum(1 for r in reportes if semana - timedelta(days=anomalias.DIAS_BASE) <= r["fecha"].date() < semana)
        motivos = {}
        for r in esta_semana:
            motivos[r["motivo"]] = motivos.get(r["motivo"], 0) + 1
        pico = anomalias.evaluar_dia(por_dia, max(por_dia, default=hoy, key=lambda d: (d >= semana, por_dia[d])))
        respuesta.update(self.serie(dias_serie, por_dia, pico))
        habitual = anteriores / 4
        lista_motivos = sorted(({"motivo": m, "cantidad": n} for m, n in motivos.items()), key=lambda x: (-x["cantidad"], x["motivo"]))
        respuesta.update({
            "titulo": "Aumento de reportes",
            "unidad": "reportes",
            "semana": len(esta_semana),
            "habitual_semanal": round(habitual, 1),
            "motivos": lista_motivos,
            "lecturas": lecturas_reportes(len(esta_semana), habitual, lista_motivos),
        })
        return respuesta

    def serie(self, dias_serie, por_dia, pico):
        return {
            "serie": [{"fecha": d.isoformat(), "etiqueta": d.strftime("%d/%m"), "valor": por_dia.get(d, 0), "pico": d == pico["dia"]}
                      for d in dias_serie],
            "media": round(pico["media"], 1),
            "desvio": round(pico["desvio"], 1),
            "umbral": round(pico["media"] + anomalias.UMBRAL_Z * max(pico["desvio"], 1), 1),
            "pico": {"fecha": pico["dia"].isoformat(), "etiqueta": pico["dia"].strftime("%d/%m"), "valor": pico["valor"],
                     "z": round(pico["z"], 1), "veces": round(pico["valor"] / pico["media"], 1) if pico["media"] else None},
        }
    def panel(self, periodo, desde=None, hasta=None, ahora=None):
        return self.calcular(periodo, desde, hasta, ahora)

    def excel(self, periodo, desde=None, hasta=None, ahora=None):
        ahora = ahora or datetime.now()
        datos = self.calcular(periodo, desde, hasta, ahora)
        inicio = datetime.combine(date.fromisoformat(datos["desde"]), time.min)
        fin = datetime.combine(date.fromisoformat(datos["hasta"]) + timedelta(days=1), time.min)
        return exportar_excel.panel_admin(datos, f"{texto_fecha(ahora.date())}, {ahora.strftime('%H:%M')} h",
                                          self.detalle.pagos(inicio, fin), self.detalle.canjes(inicio, fin))

    def informe(self, id_administrador, periodo, desde=None, hasta=None, ahora=None):
        ahora = ahora or datetime.now()
        datos = self.calcular(periodo, desde, hasta, ahora)
        datos["generado"] = f"{texto_fecha(ahora.date())}, {ahora.strftime('%H:%M')} h"
        datos["administrador"] = self.dao.nombre_administrador(id_administrador)
        datos["riesgo"] = ControladorRiesgo().riesgo(ahora.date())
        datos["calidad"] = ControladorCalidad().revisar(ahora.date())
        datos["servicios"] = ControladorServicios().estado(ahora)
        datos["respaldos"] = ControladorRespaldos().listar(ahora)
        nombre = f"informe-voyage-{datos['desde']}_a_{datos['hasta']}.pdf"
        return generar_informe(datos), nombre