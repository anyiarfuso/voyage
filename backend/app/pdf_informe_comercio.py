from io import BytesIO

from reportlab.lib.colors import HexColor, white

from app.pdf_itinerario import ALTO, ANCHO, BORDE, BORDO, CLARO, MARGEN, SUAVE, TARJETA, TEXTO, A4, CanvasNumerado, recortar

MOSTAZA = HexColor("#c98a1b")
PISTA = HexColor("#e9dcc2")
VERDE = HexColor("#3f6b3a")
ROJO = HexColor("#9b2c2c")
COLORES = [BORDO, MOSTAZA, HexColor("#7d8f5a"), HexColor("#9c8f7a"), HexColor("#3f5f7a")]
UTIL = ANCHO - 2 * MARGEN


def mezclar(valor, maximo):
    if not valor:
        return PISTA
    t = 0.2 + 0.8 * valor / maximo
    base, fondo = (0x5c, 0x1a, 0x1b), (0xf5, 0xee, 0xe0)
    return HexColor("#" + "".join(f"{round(f + (b - f) * t):02x}" for b, f in zip(base, fondo)))


def generar_informe(datos):
    salida = BytesIO()
    c = CanvasNumerado(salida, pagesize=A4, pageCompression=0)
    c.setTitle(f"Métricas Voyage · {datos['nombre_local']} · {datos['texto_periodo']}")
    c.setAuthor("Voyage")
    estado = {"y": 0}

    def pie():
        c.setFont("Helvetica", 8.5)
        c.setFillColor(SUAVE)
        c.drawString(MARGEN, 28, f"Voyage · Métricas de {datos['nombre_local']} · Uso exclusivo del comercio")

    def nueva_pagina():
        pie()
        c.showPage()
        c.setFillColor(BORDO)
        c.rect(0, ALTO - 34, ANCHO, 34, stroke=0, fill=1)
        c.setFillColor(CLARO)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(MARGEN, ALTO - 22, "Voyage")
        c.setFont("Helvetica", 8.5)
        c.drawRightString(ANCHO - MARGEN, ALTO - 22, f"{datos['nombre_local']} · {datos['texto_periodo']}")
        estado["y"] = ALTO - 64

    def espacio(alto):
        if estado["y"] - alto < 50:
            nueva_pagina()

    def titulo_seccion(texto, bajada=None, alto=60):
        espacio(alto)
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

    def sugerencia(texto):
        espacio(40)
        y = estado["y"]
        tarjeta(MARGEN, y, UTIL, 30)
        c.setFillColor(BORDO)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(MARGEN + 12, y - 19, "Sugerencia:")
        c.setFillColor(TEXTO)
        c.setFont("Helvetica", 9)
        c.drawString(MARGEN + 70, y - 19, recortar(texto, "Helvetica", 9, UTIL - 84, c))
        estado["y"] = y - 46

    c.setFillColor(BORDO)
    c.rect(0, ALTO - 150, ANCHO, 150, stroke=0, fill=1)
    c.setFillColor(CLARO)
    c.setFont("Times-Bold", 15)
    c.drawString(MARGEN, ALTO - 42, "Voyage")
    c.setFont("Helvetica", 8)
    c.drawRightString(ANCHO - MARGEN, ALTO - 40, "PANEL DE COMERCIO")
    c.setFont("Times-Bold", 28)
    c.drawString(MARGEN, ALTO - 88, f"Métricas de {recortar(datos['nombre_local'], 'Times-Bold', 28, UTIL - 160, c)}")
    c.setFont("Helvetica", 11.5)
    c.drawString(MARGEN, ALTO - 110, f"Período: {datos['texto_periodo']} ({datos['dias']} {'día' if datos['dias'] == 1 else 'días'})")
    c.setFont("Helvetica", 9)
    c.drawString(MARGEN, ALTO - 128, f"Generado el {datos['generado']}")
    estado["y"] = ALTO - 176

    r = datos["resumen"]
    titulo_seccion("Resumen del período")
    y = estado["y"]
    ancho_caja = (UTIL - 20) / 3
    cajas = [(r["canjes"], "CANJES"), (r["clientes"], "CLIENTES DISTINTOS"), (r["promos_activas"], "PROMOS ACTIVAS HOY")]
    for i, (valor, etiqueta) in enumerate(cajas):
        x = MARGEN + i * (ancho_caja + 10)
        tarjeta(x, y, ancho_caja, 66)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x + 12, y - 16, etiqueta)
        c.setFillColor(TEXTO)
        c.setFont("Times-Bold", 24)
        c.drawString(x + 12, y - 44, str(valor))
        if i == 0 and r["variacion"] is not None:
            c.setFillColor(VERDE if r["variacion"] >= 0 else ROJO)
            c.setFont("Helvetica-Bold", 8)
            c.drawString(x + 12, y - 58, f"{r['variacion']:+d}% vs. el período anterior")
    estado["y"] = y - 82
    if r["estrella"]:
        c.setFillColor(TEXTO)
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(MARGEN, estado["y"], "Promo estrella:")
        c.setFont("Helvetica", 9.5)
        texto = f"{r['estrella']['titulo']} · {r['estrella']['canjes']} canjes ({r['estrella']['porcentaje']}% del total)"
        c.drawString(MARGEN + 76, estado["y"], recortar(texto, "Helvetica", 9.5, UTIL - 80, c))
        estado["y"] -= 26

    t = datos["tendencia"]
    proy = t["proyeccion"]
    columnas = list(t["meses"])
    if proy and all(m["clave"] != proy["clave"] for m in columnas):
        columnas.append({"mes": proy["mes"], "clave": proy["clave"], "canjes": 0})
    titulo_seccion("Tendencia de canjes", "Canjes utilizados por mes", alto=240)
    y = estado["y"]
    alto_grafico = 120
    tarjeta(MARGEN, y, UTIL, alto_grafico + 56)
    base = y - alto_grafico - 30
    maximo = max([m["canjes"] for m in columnas] + [proy["valor"] if proy else 0, 1])
    ancho_slot = (UTIL - 28) / len(columnas)
    ancho_barra = min(30, ancho_slot * 0.5)
    for i, m in enumerate(columnas):
        cx = MARGEN + 14 + ancho_slot * i + ancho_slot / 2
        h = alto_grafico * 0.85 * m["canjes"] / maximo
        if m["canjes"]:
            c.setFillColor(MOSTAZA)
            c.rect(cx - ancho_barra / 2, base, ancho_barra, h, stroke=0, fill=1)
        else:
            c.setFillColor(PISTA)
            c.rect(cx - ancho_barra / 2, base, ancho_barra, 2, stroke=0, fill=1)
        etiqueta = str(m["canjes"]) if m["canjes"] else ""
        tope = h
        if proy and m["clave"] == proy["clave"]:
            hp = alto_grafico * 0.85 * proy["valor"] / maximo
            c.setStrokeColor(BORDO)
            c.setLineWidth(1)
            c.setDash(3, 2)
            c.rect(cx - ancho_barra / 2, base, ancho_barra, hp, stroke=1, fill=0)
            c.setDash()
            etiqueta = f"{m['canjes']} / {proy['valor']}*" if m["canjes"] else f"{proy['valor']}*"
            tope = max(h, hp)
        c.setFillColor(TEXTO)
        c.setFont("Helvetica-Bold", 7.5)
        c.drawCentredString(cx, base + tope + 4, etiqueta)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 8)
        c.drawCentredString(cx, base - 13, m["mes"])
    estado["y"] = y - alto_grafico - 70
    espacio(30)
    c.setFillColor(TEXTO)
    c.setFont("Helvetica", 9.5)
    if proy:
        texto = (f"Proyección para {proy['mes_largo']}: {proy['valor']} canjes (entre {proy['minimo']} y {proy['maximo']}), "
                 f"tendencia {proy['tendencia']:+d}% por mes.")
        if proy["acumulado"] is not None:
            texto += f" Llevás {proy['acumulado']}."
    else:
        texto = "Hacen falta al menos 3 meses completos con canjes para proyectar el mes que viene."
    c.drawString(MARGEN, estado["y"], recortar(texto, "Helvetica", 9.5, UTIL, c))
    estado["y"] -= 30

    pf = datos["perfiles"]
    titulo_seccion("Quiénes canjean tus promos", f"{pf['clientes']} clientes · {pf['canjes']} canjes", alto=80)
    if not pf["segmentos"]:
        c.setFillColor(SUAVE)
        c.setFont("Helvetica-Oblique", 9.5)
        c.drawString(MARGEN, estado["y"], f"Hacen falta al menos {pf['minimo']} clientes distintos en el período para mostrar perfiles.")
        estado["y"] -= 28
    for i, s in enumerate(pf["segmentos"]):
        espacio(26)
        y = estado["y"]
        color = COLORES[i % len(COLORES)]
        c.setFillColor(TEXTO)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(MARGEN, y, s["nombre"])
        c.drawRightString(ANCHO - MARGEN, y, f"{s['porcentaje']}%")
        c.setFillColor(PISTA)
        c.roundRect(MARGEN, y - 11, UTIL, 5, 2.5, stroke=0, fill=1)
        c.setFillColor(color)
        c.roundRect(MARGEN, y - 11, max(5, UTIL * s["porcentaje"] / 100), 5, 2.5, stroke=0, fill=1)
        estado["y"] = y - 26
    if pf["sin_perfil"]:
        c.setFillColor(SUAVE)
        c.setFont("Helvetica", 8.5)
        c.drawString(MARGEN, estado["y"] + 4, "1 cliente sin perfil todavía." if pf["sin_perfil"] == 1 else f"{pf['sin_perfil']} clientes sin perfil todavía.")
        estado["y"] -= 12
    if pf["sugerencia"]:
        sugerencia(pf["sugerencia"])

    hp = datos["horas_pico"]
    titulo_seccion("Horas pico", f"{hp['total']} canjes en el período", alto=260)
    y = estado["y"]
    ancho_dia = 70
    ancho_celda = (UTIL - ancho_dia) / len(hp["franjas"])
    c.setFillColor(SUAVE)
    c.setFont("Helvetica-Bold", 7.5)
    for f, nombre in enumerate(hp["franjas"]):
        c.drawCentredString(MARGEN + ancho_dia + ancho_celda * f + ancho_celda / 2, y, nombre)
    maximo = max([v for fila in hp["matriz"] for v in fila] + [1])
    for d, fila in enumerate(hp["matriz"]):
        fy = y - 22 - d * 22
        c.setFillColor(SUAVE)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(MARGEN, fy + 5, hp["dias"][d])
        for f, valor in enumerate(fila):
            x = MARGEN + ancho_dia + ancho_celda * f
            c.setFillColor(mezclar(valor, maximo))
            c.roundRect(x + 2, fy, ancho_celda - 4, 18, 4, stroke=0, fill=1)
            if valor:
                c.setFillColor(white if valor / maximo > 0.5 else TEXTO)
                c.setFont("Helvetica-Bold", 8)
                c.drawCentredString(x + ancho_celda / 2, fy + 5.5, str(valor))
    estado["y"] = y - 22 - 7 * 22 - 8
    c.setFillColor(TEXTO)
    c.setFont("Helvetica", 9.5)
    if hp["pico"]:
        nombre, horario = hp["pico"]["franja"].split(" ", 1)
        c.drawString(MARGEN, estado["y"], f"Tu mejor momento: {hp['pico']['dia'].lower()} a la {nombre.lower()}, de {horario} ({hp['pico']['cantidad']} canjes).")
    else:
        c.drawString(MARGEN, estado["y"], f"Con al menos {hp['minimo']} canjes en el período vas a ver tus horarios más fuertes.")
    estado["y"] -= 22
    if hp["flojo"]:
        sugerencia(f"Los {hp['flojo']['dia'].lower()} son tu día más flojo: probá una promo válida solo ese día.")

    estado["y"] -= 4
    espacio(70)
    y = estado["y"]
    c.setFillColor(SUAVE)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(MARGEN, y, "NOTAS")
    c.setFont("Helvetica", 8)
    notas = [
        "Se cuentan solo los canjes utilizados (validados en el local). La variación compara con un período anterior de la misma duración.",
        "La proyección usa una regresión lineal sobre los meses completos; es orientativa y no contempla estacionalidad.",
        "Los perfiles se calculan con k-means sobre todos los viajeros; por privacidad se muestran solo con 5 clientes distintos o más.",
    ]
    for i, nota in enumerate(notas):
        c.drawString(MARGEN, y - 13 - i * 11, f"· {nota}")

    pie()
    c.save()
    return salida.getvalue()