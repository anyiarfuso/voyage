from io import BytesIO

from reportlab.lib.colors import HexColor, white

from app.pdf_itinerario import ALTO, ANCHO, BORDE, BORDO, CLARO, MARGEN, SUAVE, TARJETA, TEXTO, A4, CanvasNumerado, recortar

MOSTAZA = HexColor("#c98a1b")
GRIS = HexColor("#9c8f7a")
PISTA = HexColor("#e9dcc2")
VERDE = HexColor("#3f6b3a")
ROJO = HexColor("#9b2c2c")
SERIES = [("suscripciones", "Suscripciones", BORDO), ("comercios", "Comercios", MOSTAZA), ("publicidad", "Publicidad", GRIS)]
UTIL = ANCHO - 2 * MARGEN


def dinero(valor):
    entero, decimales = f"{valor:,.2f}".split(".")
    return f"US$ {entero.replace(',', '.')},{decimales}"


def dinero_corto(valor):
    return f"US$ {round(valor):,}".replace(",", ".")


def generar_informe(datos):
    salida = BytesIO()
    c = CanvasNumerado(salida, pagesize=A4, pageCompression=0)
    c.setTitle(f"Informe Voyage · {datos['texto_periodo']}")
    c.setAuthor("Voyage · Administración Vyntex")
    estado = {"y": 0}

    def pie():
        c.setFont("Helvetica", 8.5)
        c.setFillColor(SUAVE)
        c.drawString(MARGEN, 28, "Voyage · Administración Vyntex · Informe confidencial de uso interno")

    def nueva_pagina():
        pie()
        c.showPage()
        c.setFillColor(BORDO)
        c.rect(0, ALTO - 34, ANCHO, 34, stroke=0, fill=1)
        c.setFillColor(CLARO)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(MARGEN, ALTO - 22, "Voyage")
        c.setFont("Helvetica", 8.5)
        c.drawRightString(ANCHO - MARGEN, ALTO - 22, f"Informe de métricas · {datos['texto_periodo']}")
        estado["y"] = ALTO - 64

    def espacio(alto):
        if estado["y"] - alto < 50:
            nueva_pagina()

    def titulo_seccion(texto, bajada=None):
        espacio(60)
        y = estado["y"]
        c.setFillColor(BORDO)
        c.rect(MARGEN, y - 3, 3, 16, stroke=0, fill=1)
        c.setFillColor(TEXTO)
        c.setFont("Times-Bold", 15)
        c.drawString(MARGEN + 10, y, texto)
        if bajada:
            c.setFillColor(SUAVE)
            c.setFont("Helvetica", 8.5)
            c.drawRightString(ANCHO - MARGEN, y + 2, bajada)
        estado["y"] = y - 22

    def tarjeta(x, y, ancho, alto):
        c.setFillColor(TARJETA)
        c.setStrokeColor(BORDE)
        c.setLineWidth(0.8)
        c.roundRect(x, y - alto, ancho, alto, 8, stroke=1, fill=1)

    def pastilla(x, y, porcentaje, sufijo):
        texto = f"{porcentaje:+d}% {sufijo}"
        ancho = c.stringWidth(texto, "Helvetica-Bold", 8) + 14
        c.setFillColor(VERDE if porcentaje >= 0 else ROJO)
        c.roundRect(x, y - 4, ancho, 15, 7, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x + 7, y + 0.5, texto)

    c.setFillColor(BORDO)
    c.rect(0, ALTO - 150, ANCHO, 150, stroke=0, fill=1)
    c.setFillColor(CLARO)
    c.setFont("Times-Bold", 15)
    c.drawString(MARGEN, ALTO - 42, "Voyage")
    c.setFont("Helvetica", 8)
    c.drawRightString(ANCHO - MARGEN, ALTO - 40, "ADMINISTRACIÓN VYNTEX")
    c.setFont("Times-Bold", 28)
    c.drawString(MARGEN, ALTO - 88, "Informe de métricas")
    c.setFont("Helvetica", 11.5)
    c.drawString(MARGEN, ALTO - 110, f"Período: {datos['texto_periodo']} ({datos['dias']} {'día' if datos['dias'] == 1 else 'días'})")
    c.setFont("Helvetica", 9)
    generado = f"Generado el {datos['generado']}"
    if datos.get("administrador"):
        generado += f" por {datos['administrador']}"
    c.drawString(MARGEN, ALTO - 128, generado)
    estado["y"] = ALTO - 176

    titulo_seccion("Resumen")
    y = estado["y"]
    ancho_caja = (UTIL - 30) / 4
    for i, ind in enumerate(datos["indicadores"]):
        x = MARGEN + i * (ancho_caja + 10)
        tarjeta(x, y, ancho_caja, 72)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x + 10, y - 16, ind["titulo"].upper())
        c.setFillColor(TEXTO)
        c.setFont("Times-Bold", 24)
        c.drawString(x + 10, y - 44, f"{ind['valor']:,}".replace(",", "."))
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 7.5)
        c.drawString(x + 10, y - 61, recortar(ind["detalle"], "Helvetica", 7.5, ancho_caja - 18, c))
    estado["y"] = y - 100

    ip = datos["ingresos_periodo"]
    titulo_seccion("Ingresos del período", "Pagos aprobados, en dólares")
    y = estado["y"]
    tarjeta(MARGEN, y, UTIL, 92)
    c.setFillColor(SUAVE)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(MARGEN + 14, y - 18, "TOTAL")
    c.setFillColor(TEXTO)
    c.setFont("Times-Bold", 26)
    c.drawString(MARGEN + 14, y - 50, dinero(ip["total"]))
    if ip["variacion"] is not None:
        pastilla(MARGEN + 14, y - 74, ip["variacion"], f"vs. {ip['anterior']}")
    else:
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 8.5)
        c.drawString(MARGEN + 14, y - 72, f"Sin ingresos en {ip['anterior']} para comparar")
    x0 = MARGEN + 230
    ancho_col = (UTIL - 230 - 14) / 3
    for i, (clave, nombre, color) in enumerate(SERIES):
        x = x0 + i * ancho_col
        c.setFillColor(color)
        c.circle(x + 4, y - 15, 3.5, stroke=0, fill=1)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x + 12, y - 18, nombre.upper())
        c.setFillColor(TEXTO)
        c.setFont("Helvetica-Bold", 12.5)
        c.drawString(x, y - 42, dinero_corto(ip[clave]))
        parte = round(ip[clave] * 100 / ip["total"]) if ip["total"] else 0
        c.setFillColor(PISTA)
        c.roundRect(x, y - 62, ancho_col - 16, 6, 3, stroke=0, fill=1)
        if parte:
            c.setFillColor(color)
            c.roundRect(x, y - 62, max(6, (ancho_col - 16) * parte / 100), 6, 3, stroke=0, fill=1)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 8)
        c.drawString(x, y - 77, f"{parte}% del total")
    estado["y"] = y - 110

    ingresos = datos["ingresos"]
    proy = datos.get("proyeccion")
    columnas = list(ingresos)
    if proy and all(m["clave"] != proy["clave"] for m in ingresos):
        columnas.append({"mes": proy["mes"], "clave": proy["clave"], "suscripciones": 0, "comercios": 0, "publicidad": 0})
    titulo_seccion("Ingresos por mes", "Suscripciones, comercios y publicidad")
    espacio(230)
    y = estado["y"]
    alto_grafico = 115
    tarjeta(MARGEN, y, UTIL, alto_grafico + 70)
    base = y - alto_grafico - 30
    maximo = max([sum(m[s[0]] for s in SERIES) for m in ingresos] + [proy["valor"] if proy else 0, 1])
    c.setStrokeColor(BORDE)
    c.setLineWidth(0.5)
    c.setDash(2, 3)
    for paso in (0.5, 1):
        linea = base + alto_grafico * paso * 0.88
        c.line(MARGEN + 14, linea, ANCHO - MARGEN - 14, linea)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 7)
        c.drawString(MARGEN + 14, linea + 3, dinero_corto(maximo * paso))
    c.setDash()
    ancho_slot = (UTIL - 28 - 50) / len(columnas)
    ancho_barra = min(34, ancho_slot * 0.55)
    for i, m in enumerate(columnas):
        cx = MARGEN + 64 + ancho_slot * i + ancho_slot / 2
        altura = base
        total = 0
        for clave, _, color in SERIES:
            if m[clave] > 0:
                h = alto_grafico * 0.88 * m[clave] / maximo
                c.setFillColor(color)
                c.rect(cx - ancho_barra / 2, altura, ancho_barra, h, stroke=0, fill=1)
                altura += h
                total += m[clave]
        es_proyeccion = proy and m["clave"] == proy["clave"]
        if es_proyeccion:
            alto_proy = alto_grafico * 0.88 * proy["valor"] / maximo
            c.setStrokeColor(BORDO)
            c.setLineWidth(1)
            c.setDash(3, 2)
            c.rect(cx - ancho_barra / 2, base, ancho_barra, alto_proy, stroke=1, fill=0)
            c.setDash()
            c.setFillColor(BORDO)
            c.setFont("Helvetica-Bold", 7.5)
            c.drawCentredString(cx, base + max(alto_proy, altura - base) + 4, f"{dinero_corto(proy['valor'])} (proy.)")
        elif total:
            c.setFillColor(TEXTO)
            c.setFont("Helvetica-Bold", 7.5)
            c.drawCentredString(cx, altura + 4, dinero_corto(total))
        else:
            c.setFillColor(PISTA)
            c.rect(cx - ancho_barra / 2, base, ancho_barra, 2, stroke=0, fill=1)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 8)
        c.drawCentredString(cx, base - 13, m["mes"])
    x = MARGEN + 14
    for _, nombre, color in SERIES:
        c.setFillColor(color)
        c.circle(x + 4, y - alto_grafico - 57, 3.5, stroke=0, fill=1)
        c.setFillColor(TEXTO)
        c.setFont("Helvetica", 8.5)
        c.drawString(x + 12, y - alto_grafico - 60, nombre)
        x += c.stringWidth(nombre, "Helvetica", 8.5) + 30
    if proy:
        c.setStrokeColor(BORDO)
        c.setLineWidth(1)
        c.setDash(3, 2)
        c.rect(x, y - alto_grafico - 61, 12, 9, stroke=1, fill=0)
        c.setDash()
        c.setFillColor(TEXTO)
        c.drawString(x + 18, y - alto_grafico - 60, "Proyección")
    estado["y"] = y - alto_grafico - 98

    titulo_seccion("Proyección de ingresos", "Ciencia de datos · regresión lineal")
    y = estado["y"]
    if not proy:
        tarjeta(MARGEN, y, UTIL, 46)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica-Oblique", 9.5)
        c.drawString(MARGEN + 14, y - 27, "Hacen falta al menos 3 meses completos con ingresos para proyectar el próximo mes.")
        estado["y"] = y - 70
    else:
        tarjeta(MARGEN, y, UTIL, 100)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(MARGEN + 14, y - 18, f"INGRESOS ESPERADOS PARA {proy['mes_largo'].upper()}")
        c.setFillColor(BORDO)
        c.setFont("Times-Bold", 26)
        c.drawString(MARGEN + 14, y - 50, dinero(proy["valor"]))
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 8.5)
        c.drawString(MARGEN + 14, y - 68, f"Entre {dinero_corto(proy['minimo'])} y {dinero_corto(proy['maximo'])} (intervalo aproximado del 95%)")
        if proy["acumulado"] is not None:
            c.drawString(MARGEN + 14, y - 82, f"Llevás {dinero_corto(proy['acumulado'])} este mes: {proy.get('avance') or 0}% de lo proyectado")
        x0 = MARGEN + 300
        datos_modelo = [
            (f"{proy['tendencia']:+d}%", "Tendencia mensual"),
            (f"{proy['r2']:.2f}".replace(".", ","), "Ajuste del modelo (R cuadrado)"),
            (str(proy["meses_usados"]), "Meses completos usados"),
        ]
        for i, (valor, etiqueta) in enumerate(datos_modelo):
            fy = y - 22 - i * 25
            c.setFillColor(TEXTO)
            c.setFont("Helvetica-Bold", 11)
            c.drawString(x0, fy, valor)
            c.setFillColor(SUAVE)
            c.setFont("Helvetica", 8.5)
            c.drawString(x0 + 50, fy + 1, etiqueta)
        c.setFont("Helvetica", 7.5)
        c.drawString(MARGEN + 14, y - 93, "Estimación por mínimos cuadrados sobre los meses completos del gráfico. Es orientativa: con pocos meses el margen de error es mayor.")
        estado["y"] = y - 128

    nueva_pagina()
    titulo_seccion("Detalle de ingresos por mes")

    def tabla(columnas, filas, vacio):
        anchos = [col[1] for col in columnas]
        espacio(40 + 20 * max(1, len(filas)))
        y = estado["y"]
        c.setFillColor(TARJETA)
        c.rect(MARGEN, y - 6, UTIL, 18, stroke=0, fill=1)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica-Bold", 8)
        x = MARGEN + 10
        for (titulo, ancho, derecha), _ in zip(columnas, anchos):
            if derecha:
                c.drawRightString(x + ancho - 10, y, titulo)
            else:
                c.drawString(x, y, titulo)
            x += ancho
        y -= 20
        if not filas:
            c.setFillColor(SUAVE)
            c.setFont("Helvetica-Oblique", 9)
            c.drawString(MARGEN + 10, y, vacio)
            y -= 20
        for fila in filas:
            x = MARGEN + 10
            for (titulo, ancho, derecha), valor in zip(columnas, fila):
                c.setFillColor(TEXTO)
                c.setFont("Helvetica", 9.5)
                if derecha:
                    c.drawRightString(x + ancho - 10, y, valor)
                else:
                    c.drawString(x, y, recortar(valor, "Helvetica", 9.5, ancho - 12, c))
                x += ancho
            c.setStrokeColor(BORDE)
            c.setLineWidth(0.5)
            c.line(MARGEN, y - 7, ANCHO - MARGEN, y - 7)
            y -= 20
        estado["y"] = y - 14

    filas_mes = [[m["mes"]] + [dinero(m[s[0]]) for s in SERIES] + [dinero(sum(m[s[0]] for s in SERIES))] for m in ingresos]
    tabla([("MES", 95, False), ("SUSCRIPCIONES", 105, True), ("COMERCIOS", 100, True), ("PUBLICIDAD", 100, True), ("TOTAL", 99, True)],
          filas_mes, "Sin ingresos")

    titulo_seccion("Planes Premium vendidos")
    tabla([("PLAN", 250, False), ("VENTAS", 100, True), ("IMPORTE", 149, True)],
          [[p["nombre"], str(p["cantidad"]), dinero(p["total"])] for p in datos["planes_vendidos"]],
          "No se vendieron planes Premium en el período")

    def ranking(x, y, ancho, alto, titulo, filas, unidad, vacio):
        tarjeta(x, y, ancho, alto)
        c.setFillColor(TEXTO)
        c.setFont("Times-Bold", 13)
        c.drawString(x + 14, y - 22, titulo)
        if not filas:
            c.setFillColor(SUAVE)
            c.setFont("Helvetica-Oblique", 9)
            c.drawString(x + 14, y - 46, vacio)
            return
        maximo = max(f["cantidad"] for f in filas)
        fy = y - 46
        for i, f in enumerate(filas):
            c.setFillColor(BORDO)
            c.setFont("Helvetica-Bold", 9)
            c.drawString(x + 14, fy, f"{i + 1}.")
            c.setFillColor(TEXTO)
            c.setFont("Helvetica", 9.5)
            c.drawString(x + 28, fy, recortar(f["nombre"], "Helvetica", 9.5, ancho - 100, c))
            c.setFont("Helvetica-Bold", 9)
            c.drawRightString(x + ancho - 14, fy, f"{f['cantidad']} {unidad if f['cantidad'] == 1 else unidad + 's'}")
            c.setFillColor(PISTA)
            c.roundRect(x + 28, fy - 10, ancho - 42, 4, 2, stroke=0, fill=1)
            c.setFillColor(MOSTAZA if i else BORDO)
            c.roundRect(x + 28, fy - 10, max(4, (ancho - 42) * f["cantidad"] / maximo), 4, 2, stroke=0, fill=1)
            fy -= 25

    alto_ranking = 52 + 25 * max(len(datos["destinos_top"]), len(datos["comercios_top"]), 1)
    titulo_seccion("Rankings del período")
    espacio(alto_ranking + 8)
    y = estado["y"]
    mitad = (UTIL - 12) / 2
    ranking(MARGEN, y, mitad, alto_ranking, "Destinos más elegidos", datos["destinos_top"], "viaje", "No hay viajes que empiecen en el período")
    ranking(MARGEN + mitad + 12, y, mitad, alto_ranking, "Comercios con más canjes", datos["comercios_top"], "canje", "No hubo canjes en el período")
    estado["y"] = y - alto_ranking - 22

    titulo_seccion("Actividad de la plataforma")
    espacio(80)
    y = estado["y"]
    act = datos["actividad"]
    cajas = [(act["promociones_activas"], "Promociones activas", "Al día de hoy"),
             (act["reportes"], "Reportes de promociones", "Recibidos en el período"),
             (act["consultas"], "Consultas de soporte", "Recibidas en el período")]
    ancho_caja = (UTIL - 20) / 3
    for i, (valor, titulo, detalle) in enumerate(cajas):
        x = MARGEN + i * (ancho_caja + 10)
        tarjeta(x, y, ancho_caja, 60)
        c.setFillColor(TEXTO)
        c.setFont("Times-Bold", 20)
        c.drawString(x + 12, y - 28, str(valor))
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(x + 12, y - 42, titulo)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 8)
        c.drawString(x + 12, y - 53, detalle)
    estado["y"] = y - 86


    perfiles = datos.get("perfiles")
    if perfiles:
        if perfiles["segmentos"]:
            bajada = f"k-means · k = {perfiles['k']} · silhouette {str(perfiles['silhouette']).replace('.', ',')}"
        else:
            bajada = "Ciencia de datos · k-means"
        titulo_seccion("Perfiles de viajeros", bajada)
        tabla([("SEGMENTO", 150, False), ("VIAJEROS", 70, True), ("RASGOS", 214, False), ("PREMIUM", 65, True)],
              [[s["nombre"], f"{s['cantidad']} ({s['porcentaje']}%)", " · ".join(s["rasgos"][:3]), f"{s['premium']}%"]
               for s in perfiles["segmentos"]],
              f"Hacen falta al menos {perfiles['minimo']} viajeros con preferencias o actividades para segmentar")
    espacio(60 + 34 * len(datos["para_revisar"]) + 60)
    riesgo = datos.get("riesgo")
    if riesgo:
        espacio(330)
        titulo_seccion("Suscriptores en riesgo", "Ciencia de datos · regresión logística")
        if not riesgo["listo"]:
            y = estado["y"]
            tarjeta(MARGEN, y, UTIL, 46)
            c.setFillColor(SUAVE)
            c.setFont("Helvetica-Oblique", 9.5)
            c.drawString(MARGEN + 14, y - 27, f"Hacen falta al menos {riesgo['minimo']} suscripciones vencidas para entrenar el modelo "
                                              f"(hay {riesgo['entrenadas']}).")
            estado["y"] = y - 70
        else:
            y = estado["y"]
            r = riesgo["resumen"]
            cajas = [(r["alto"], "Riesgo alto", ROJO), (r["medio"], "Riesgo medio", MOSTAZA), (r["bajo"], "Riesgo bajo", VERDE),
                     (r["cancelaron"], "Ya cancelaron", GRIS)]
            ancho_caja = (UTIL - 30) / 4
            for i, (valor, titulo, color) in enumerate(cajas):
                x = MARGEN + i * (ancho_caja + 10)
                tarjeta(x, y, ancho_caja, 56)
                c.setFillColor(color)
                c.rect(x, y - 56, 4, 56, stroke=0, fill=1)
                c.setFillColor(TEXTO)
                c.setFont("Times-Bold", 20)
                c.drawString(x + 14, y - 28, str(valor))
                c.setFillColor(SUAVE)
                c.setFont("Helvetica-Bold", 8)
                c.drawString(x + 14, y - 44, titulo.upper())
            c.setFont("Helvetica", 8.5)
            modelo = f"Entrenado con {riesgo['entrenadas']} suscripciones vencidas · abandono histórico {riesgo['tasa_abandono']}%"
            if riesgo.get("precision") is not None:
                modelo += f" · acierta el {riesgo['precision']}% en validación cruzada"
            c.drawString(MARGEN, y - 72, modelo)
            if riesgo.get("factores"):
                c.drawString(MARGEN, y - 85, recortar("Lo que más pesa: " + " · ".join(
                    f"{f['factor']} ({f['efecto'].lower()})" for f in riesgo["factores"]), "Helvetica", 8.5, UTIL, c))
            estado["y"] = y - 108
            tabla([("SUSCRIPTOR", 118, False), ("PLAN", 124, False), ("VENCE", 44, True), ("RIESGO", 50, True), ("MOTIVO PRINCIPAL", 163, False)],
                  [[s["nombre"], s["plan"], f"{s['vence_en']} d", f"{s['probabilidad']}%", s["motivos"][0] if s["motivos"] else ""]
                   for s in riesgo["suscriptores"][:10]],
                  "Ningún suscriptor activo tiene riesgo alto o medio")

    calidad = datos.get("calidad")
    if calidad:
        espacio(80 + 20 * len(calidad["chequeos"]))
        titulo_seccion("Calidad de datos", f"Puntaje {calidad['puntaje']}/100 · {calidad['calificacion']}")
        tabla([("CHEQUEO", 230, False), ("IMPORTANCIA", 80, False), ("AFECTADOS", 189, True)],
              [[ch["titulo"], ch["severidad"], f"{ch['afectados']} de {ch['total']} {ch['unidad']}" if ch["afectados"] else "Sin problemas"]
               for ch in calidad["chequeos"]],
              "Sin chequeos")

    servicios = datos.get("servicios")
    if servicios:
        espacio(110 + 20 * len(servicios["servicios"]))
        titulo_seccion("Servicios externos", "Últimas 24 horas")
        tabla([("SERVICIO", 130, False), ("PROVEEDOR", 130, False), ("ESTADO", 85, False), ("ÉXITO", 70, True), ("P95", 84, True)],
              [[s["servicio"], s["proveedor"], s["estado"], f"{s['exito']}%" if s["exito"] is not None else "-",
                f"{str(s['p95_s']).replace('.', ',')} s" if s["p95_s"] is not None else "-"] for s in servicios["servicios"]],
              "Sin servicios")
        respaldos = datos.get("respaldos")
        if respaldos is not None:
            espacio(24)
            c.setFillColor(TEXTO if respaldos["al_dia"] else ROJO)
            c.setFont("Helvetica", 9)
            if respaldos["ultimo"]:
                texto = (f"Último respaldo de la base: {respaldos['ultimo']['fecha']} ({respaldos['ultimo']['hace']}) · "
                         f"{len(respaldos['respaldos'])} de {respaldos['conservados']} guardados")
            else:
                texto = "Todavía no hay respaldos de la base guardados."
            c.drawString(MARGEN, estado["y"], texto)
            estado["y"] -= 30
    titulo_seccion("Para revisar", "Pendientes al momento de generar el informe")
    for fila in datos["para_revisar"]:
        espacio(34)
        y = estado["y"]
        c.setFillColor(TEXTO)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(MARGEN + 10, y, fila["titulo"])
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 8.5)
        c.drawString(MARGEN + 10, y - 12, recortar(fila["detalle"], "Helvetica", 8.5, UTIL - 80, c))
        c.setFillColor(BORDO if fila["cantidad"] else PISTA)
        c.circle(ANCHO - MARGEN - 18, y - 4, 11, stroke=0, fill=1)
        c.setFillColor(white if fila["cantidad"] else SUAVE)
        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(ANCHO - MARGEN - 18, y - 7, str(fila["cantidad"]))
        c.setStrokeColor(BORDE)
        c.setLineWidth(0.5)
        c.line(MARGEN, y - 22, ANCHO - MARGEN, y - 22)
        estado["y"] = y - 34

    estado["y"] -= 4
    espacio(116)
    y = estado["y"]
    c.setFillColor(SUAVE)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(MARGEN, y, "NOTAS")
    c.setFont("Helvetica", 8)
    notas = [
        "Usuarios activos, suscriptores Premium y comercios activos muestran la situación al cierre del período o al día de hoy.",
        "Los usuarios nuevos se cuentan por la fecha en que aceptaron los términos y condiciones.",
        "Las comparaciones usan un período de la misma duración inmediatamente anterior (en Mes, los mismos días del mes anterior).",
        "Los ingresos incluyen solo pagos aprobados. Los importes están expresados en dólares estadounidenses.",
        "Los destinos se cuentan por los viajes no cancelados cuya fecha de inicio cae dentro del período.",
        "La proyección usa una regresión lineal simple sobre los ingresos mensuales; no contempla estacionalidad.",
        "Las anomalías comparan los canjes del día con los 28 días anteriores (puntaje z de 3 o más) y los reportes de la semana con el promedio semanal.",
        "Los perfiles agrupan a los viajeros por intereses, presupuesto, ritmo y viajes grupales con k-means; k se elige por silhouette.",
        "El riesgo de abandono usa una regresión logística entrenada con las suscripciones vencidas; la precisión sale de validación cruzada de 5 grupos.",
    ]
    for i, nota in enumerate(notas):
        c.drawString(MARGEN, y - 13 - i * 11, f"· {nota}")

    pie()
    c.save()
    return salida.getvalue()