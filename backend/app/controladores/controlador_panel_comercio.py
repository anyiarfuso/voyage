import math
from datetime import datetime, time, timedelta
from app import exportar_excel, perfiles
from app.persistencia.panel_admin_dao import PanelAdminDao
from app.controladores.controlador_canjear_promocion import VALIDEZ_CODIGO, texto_beneficio
from app.controladores.controlador_panel_admin import MESES as MESES_CORTOS, a_fecha, proyectar, restar_meses, texto_fecha, texto_rango
from app.pdf_informe_comercio import generar_informe
from app.persistencia.panel_comercio_dao import PanelComercioDao
from app.persistencia.promocion_dao import PromocionDao
from app.persistencia.detalle_dao import DetalleDao


PERIODOS = ["Hoy", "Semana", "Mes"]
ESTADOS = ["Todos", "Utilizado", "Pendiente", "Expirado"]
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
LARGO_MINIMO_BUSQUEDA = 2
RESULTADOS_BUSQUEDA = 5
CANJES_POR_PAGINA = 10


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


def rango(periodo, ahora):
    hoy = datetime.combine(ahora.date(), time.min)
    if periodo == "Hoy":
        return hoy, hoy + timedelta(days=1), hoy - timedelta(days=1), "vs. ayer"
    if periodo == "Semana":
        inicio = hoy - timedelta(days=hoy.weekday())
        return inicio, inicio + timedelta(days=7), inicio - timedelta(days=7), "vs. semana pasada"
    inicio = hoy.replace(day=1)
    anterior = (inicio - timedelta(days=1)).replace(day=1)
    siguiente = (inicio + timedelta(days=32)).replace(day=1)
    return inicio, siguiente, anterior, f"vs. {MESES[anterior.month - 1]}"

PERIODOS_METRICAS = ("30", "90", "anio", "rango")
MAX_DIAS_METRICAS = 366
MINIMO_CLIENTES = 5
SUGERENCIAS = {
    "Cultura": "Tus clientes son muy culturales: probá una promo de mediodía o un descuento mostrando la entrada de un museo.",
    "Gastronomía": "Tus clientes aman comer bien: un menú degustación o un 2x1 en platos principales suele funcionar.",
    "Vida nocturna": "Tus clientes salen de noche: probá un after office o un 2x1 en tragos después de las 20 h.",
    "Naturaleza": "Tus clientes van de excursión: algo para llevar o un descuento temprano antes de salir les sirve.",
}
DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
FRANJAS = [("Mañana", 6, 12), ("Mediodía", 12, 16), ("Tarde", 16, 20), ("Noche", 20, 24), ("Madrugada", 0, 6)]
MINIMO_HORAS_PICO = 10


def franja_de(hora):
    return next(i for i, (_, desde, hasta) in enumerate(FRANJAS) if desde <= hora < hasta)
class ControladorPanelComercio:

    def __init__(self):
        self.promocion_dao = PromocionDao()
        self.panel_dao = PanelComercioDao()
        self.detalle = DetalleDao()

    def detalle_promocion(self, id_usuario, id_promocion):
        comercio = self.verificar_comercio(id_usuario)
        vencidos_desde = datetime.now() - VALIDEZ_CODIGO
        promocion, por_estado, ultimos = self.panel_dao.get_promocion(comercio["cuit"], id_promocion, vencidos_desde)
        if promocion is None:
            raise ErrorCasoDeUso("promocion", "La promoción no existe")
        cantidades = {"Utilizado": 0, "Pendiente": 0, "Expirado": 0}
        for fila in por_estado:
            cantidades[fila["estado"]] = fila["cantidad"]
        return {
            "id_promocion": promocion["id_promocion"],
            "titulo_promo": promocion["titulo_promo"],
            "descripcion": promocion["descripcion"],
            "tipo_beneficio": promocion["tipo_beneficio"],
            "beneficio": texto_beneficio(promocion),
            "compra_minima": promocion["compra_minima"],
            "dias_validos": promocion["dias_validos"].split(",") if promocion["dias_validos"] else [],
            "fecha_inicio": promocion["fecha_inicio"],
            "fecha_fin": promocion["fecha_fin"],
            "cantidad_max_canjes": promocion["cantidad_max_canjes"],
            "estado": promocion["estado"],
            "visible": bool(promocion["visible"]),
            "canjes": cantidades,
            "ultimos_canjes": [{"codigo_temporal": c["codigo_temporal"], "fecha": c["fecha"], "estado": c["estado"]} for c in ultimos],
        }

    def buscar(self, id_usuario, texto):
        comercio = self.verificar_comercio(id_usuario)
        texto = " ".join(texto.split())
        if len(texto) < LARGO_MINIMO_BUSQUEDA:
            return {"promociones": [], "canjes": []}
        promociones, canjes = self.panel_dao.buscar(comercio["cuit"], texto, RESULTADOS_BUSQUEDA)
        vencidos_desde = datetime.now() - VALIDEZ_CODIGO
        return {
            "promociones": [{
                "id_promocion": p["id_promocion"],
                "titulo_promo": p["titulo_promo"],
                "beneficio": texto_beneficio(p),
                "estado": p["estado"],
            } for p in promociones],
            "canjes": [{
                "codigo_temporal": c["codigo_temporal"],
                "id_promocion": c["id_promocion"],
                "titulo_promo": c["titulo_promo"],
                "fecha": c["fecha"],
                "estado": "Expirado" if c["estado_canje"] == "Pendiente" and c["fecha"] <= vencidos_desde else c["estado_canje"],
            } for c in canjes],
        }

    def canjes(self, id_usuario, periodo, estado="Todos", pagina=1):
        if periodo not in PERIODOS:
            raise ErrorCasoDeUso("periodo", "El período no es válido")
        if estado not in ESTADOS:
            raise ErrorCasoDeUso("estado", "El estado no es válido")
        comercio = self.verificar_comercio(id_usuario)
        ahora = datetime.now()
        vencidos_desde = ahora - VALIDEZ_CODIGO
        desde, hasta, anterior, comparado = rango(periodo, ahora)
        actuales = self.panel_dao.contar(comercio["cuit"], desde, hasta, vencidos_desde)
        previos = self.panel_dao.contar(comercio["cuit"], anterior, desde, vencidos_desde)
        usados, usados_antes = actuales.get("Utilizado", 0), previos.get("Utilizado", 0)
        filtro = None if estado == "Todos" else estado
        total, _ = self.panel_dao.canjes_entre(comercio["cuit"], desde, hasta, vencidos_desde, filtro, 0, 0)
        paginas = max(1, math.ceil(total / CANJES_POR_PAGINA))
        pagina = min(pagina, paginas)
        _, filas = self.panel_dao.canjes_entre(
            comercio["cuit"], desde, hasta, vencidos_desde, filtro, CANJES_POR_PAGINA, (pagina - 1) * CANJES_POR_PAGINA,
        )
        return {
            "nombre_local": comercio["nombre_local"],
            "periodo": periodo,
            "estado": estado,
            "pagina": pagina,
            "paginas": paginas,
            "total": total,
            "por_pagina": CANJES_POR_PAGINA,
            "canjes_periodo": usados,
            "variacion": round((usados - usados_antes) * 100 / usados_antes) if usados_antes else None,
            "comparado_con": comparado,
            "sin_usar": self.panel_dao.sin_usar(comercio["cuit"], vencidos_desde),
            "expirados_periodo": actuales.get("Expirado", 0),
            "canjes": [{
                "codigo_temporal": c["codigo_temporal"],
                "titulo_promo": c["titulo_promo"],
                "fecha": c["fecha"],
                "estado": c["estado"],
            } for c in filas],
        }
    def periodo_metricas(self, periodo, desde, hasta, ahora):
        hoy = ahora.date()
        if periodo not in PERIODOS_METRICAS:
            raise ErrorCasoDeUso("periodo", "El período tiene que ser 30 días, 90 días, este año o un rango de fechas")
        if periodo == "30":
            inicio = hoy - timedelta(days=29)
        elif periodo == "90":
            inicio = hoy - timedelta(days=89)
        elif periodo == "anio":
            inicio = hoy.replace(month=1, day=1)
        fin = hoy
        if periodo == "rango":
            try:
                inicio, fin = a_fecha(desde, "desde"), a_fecha(hasta, "hasta")
            except Exception as e:
                raise ErrorCasoDeUso("fechas", getattr(e, "mensaje", "Las fechas no son válidas"))
            if inicio > fin:
                raise ErrorCasoDeUso("fechas", "La fecha desde tiene que ser anterior o igual a la fecha hasta")
            if fin > hoy:
                raise ErrorCasoDeUso("fechas", "La fecha hasta no puede ser posterior a hoy")
            if (fin - inicio).days + 1 > MAX_DIAS_METRICAS:
                raise ErrorCasoDeUso("fechas", "El rango puede abarcar como máximo un año")
        dias = (fin - inicio).days + 1
        d_desde = datetime.combine(inicio, time.min)
        return {"periodo": periodo, "inicio": inicio, "fin": fin, "dias": dias, "desde": d_desde,
                "hasta": datetime.combine(fin + timedelta(days=1), time.min),
                "anterior": d_desde - timedelta(days=dias), "texto": texto_rango(inicio, fin)}

    def meses_tendencia(self, p):
        if p["periodo"] == "rango":
            meses, actual = [], p["inicio"].replace(day=1)
            while actual <= p["fin"]:
                meses.append(actual)
                actual = restar_meses(actual, -1)
            return meses
        cantidad = max(6, p["fin"].month) if p["periodo"] == "anio" else 6
        return [restar_meses(p["fin"], i) for i in range(cantidad - 1, -1, -1)]

    def tendencia(self, cuit, p, hoy):
        meses = self.meses_tendencia(p)
        desde = p["desde"] if p["periodo"] == "rango" else datetime.combine(meses[0], time.min)
        por_mes = self.panel_dao.canjes_por_mes(cuit, desde, p["hasta"])
        cantidades = [por_mes.get(m.strftime("%Y-%m"), 0) for m in meses]
        proyeccion = proyectar(meses, cantidades, hoy)
        if proyeccion:
            for clave in ("valor", "minimo", "maximo"):
                proyeccion[clave] = round(proyeccion[clave])
            if proyeccion["acumulado"] is not None:
                proyeccion["acumulado"] = round(proyeccion["acumulado"])
        varios_anios = meses[0].year != meses[-1].year
        return {
            "meses": [{"mes": MESES_CORTOS[m.month - 1] + (f" {str(m.year)[2:]}" if varios_anios else ""),
                       "clave": m.strftime("%Y-%m"), "canjes": c} for m, c in zip(meses, cantidades)],
            "proyeccion": proyeccion,
        }

    def perfiles_clientes(self, cuit, p, hoy):
        clientes = self.panel_dao.clientes(cuit, p["desde"], p["hasta"])
        resultado = {"clientes": len(clientes), "canjes": sum(clientes.values()), "minimo": MINIMO_CLIENTES,
                     "segmentos": [], "sin_perfil": 0, "sugerencia": None}
        if len(clientes) < MINIMO_CLIENTES:
            return resultado
        viajeros, categorias = PanelAdminDao().datos_para_perfiles(hoy)
        agrupados = perfiles.segmentar(viajeros, categorias, con_ids=True)
        segmentos = []
        for s in agrupados["segmentos"]:
            propios = [i for i in s["ids"] if i in clientes]
            if propios:
                segmentos.append({"nombre": s["nombre"], "principal": s["principal"], "clientes": len(propios),
                                  "canjes": sum(clientes[i] for i in propios)})
        con_perfil = sum(s["clientes"] for s in segmentos)
        for s in segmentos:
            s["porcentaje"] = round(s["clientes"] * 100 / len(clientes))
        segmentos.sort(key=lambda s: (-s["clientes"], -s["canjes"]))
        resultado["segmentos"] = segmentos
        resultado["sin_perfil"] = len(clientes) - con_perfil
        if segmentos:
            resultado["sugerencia"] = SUGERENCIAS.get(segmentos[0]["principal"])
        return resultado

    def horas_pico(self, cuit, p):
        matriz = [[0] * len(FRANJAS) for _ in DIAS_SEMANA]
        for fila in self.panel_dao.canjes_por_franja(cuit, p["desde"], p["hasta"]):
            matriz[fila["dia"]][franja_de(fila["hora"])] += fila["cantidad"]
        total = sum(map(sum, matriz))
        resultado = {"dias": DIAS_SEMANA, "franjas": [f"{n} {d}–{h} h" for n, d, h in FRANJAS], "matriz": matriz,
                     "total": total, "minimo": MINIMO_HORAS_PICO, "pico": None, "flojo": None}
        if total < MINIMO_HORAS_PICO:
            return resultado
        dia, franja = max(((d, f) for d in range(7) for f in range(len(FRANJAS))), key=lambda c: matriz[c[0]][c[1]])
        resultado["pico"] = {"dia": DIAS_SEMANA[dia], "franja": resultado["franjas"][franja], "cantidad": matriz[dia][franja]}
        totales = [sum(f) for f in matriz]
        flojo = min(range(7), key=lambda d: (totales[d], d))
        if totales[flojo] < max(totales):
            resultado["flojo"] = {"dia": DIAS_SEMANA[flojo], "cantidad": totales[flojo]}
        return resultado

    def resumen(self, cuit, p):
        datos, estrella = self.panel_dao.resumen_periodo(cuit, p["desde"], p["hasta"], p["anterior"])
        canjes, anteriores = int(datos["canjes"] or 0), int(datos["anteriores"] or 0)
        return {
            "canjes": canjes,
            "variacion": round((canjes - anteriores) * 100 / anteriores) if anteriores else None,
            "clientes": datos["clientes"],
            "promos_activas": datos["activas"],
            "estrella": {"titulo": estrella["titulo_promo"], "canjes": estrella["canjes"],
                         "porcentaje": round(estrella["canjes"] * 100 / canjes)} if estrella else None,
        }

    def metricas(self, id_usuario, periodo="90", desde=None, hasta=None, ahora=None):
        comercio = self.verificar_comercio(id_usuario)
        ahora = ahora or datetime.now()
        p = self.periodo_metricas(periodo, desde, hasta, ahora)
        return {
            "periodo": periodo,
            "desde": p["inicio"].isoformat(),
            "hasta": p["fin"].isoformat(),
            "dias": p["dias"],
            "texto_periodo": p["texto"],
            "nombre_local": comercio.get("nombre_local") or comercio.get("razon_social"),
            "resumen": self.resumen(comercio["cuit"], p),
            "tendencia": self.tendencia(comercio["cuit"], p, ahora.date()),
            "perfiles": self.perfiles_clientes(comercio["cuit"], p, ahora.date()),
            "horas_pico": self.horas_pico(comercio["cuit"], p),
        }

    def informe(self, id_usuario, periodo="90", desde=None, hasta=None, ahora=None):
        ahora = ahora or datetime.now()
        datos = self.metricas(id_usuario, periodo, desde, hasta, ahora)
        datos["generado"] = f"{texto_fecha(ahora.date())}, {ahora.strftime('%H:%M')} h"
        return generar_informe(datos), f"metricas-voyage-{datos['desde']}_a_{datos['hasta']}.pdf"    
    def excel(self, id_usuario, periodo="90", desde=None, hasta=None, ahora=None):
        ahora = ahora or datetime.now()
        datos = self.metricas(id_usuario, periodo, desde, hasta, ahora)
        comercio = self.verificar_comercio(id_usuario)
        p = self.periodo_metricas(periodo, desde, hasta, ahora)
        canjes = self.detalle.canjes(p["desde"], p["hasta"], comercio["cuit"])
        return exportar_excel.metricas_comercio(datos, f"{texto_fecha(ahora.date())}, {ahora.strftime('%H:%M')} h", canjes)
    def verificar_comercio(self, id_usuario):
        comercio = self.promocion_dao.get_comercio(id_usuario)
        if comercio is None:
            raise ErrorCasoDeUso("comercio", "Todavía no registraste tu comercio")
        if comercio["estado_solicitud"] != "Aprobada":
            raise ErrorCasoDeUso("aprobacion", "Tu solicitud de alta todavía no fue aprobada")
        return comercio