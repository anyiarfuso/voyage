from io import BytesIO

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

BORDO = HexColor("#4e1a1c")
TEXTO = HexColor("#2a1314")
SUAVE = HexColor("#6e5a4c")
TARJETA = HexColor("#efe6d2")
BORDE = HexColor("#d3c2a0")
CLARO = HexColor("#e2d5b5")
MARGEN = 48
ANCHO, ALTO = A4
FILA = 20


class CanvasNumerado(canvas.Canvas):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.paginas = []

    def showPage(self):
        self.paginas.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        self.paginas.append(dict(self.__dict__))
        total = len(self.paginas)
        for numero, estado in enumerate(self.paginas, start=1):
            self.__dict__.update(estado)
            self.setFont("Helvetica", 8.5)
            self.setFillColor(SUAVE)
            self.drawRightString(ANCHO - MARGEN, 28, f"Página {numero} de {total}")
            super().showPage()
        super().save()


def recortar(texto, fuente, tamanio, ancho, c):
    if c.stringWidth(texto, fuente, tamanio) <= ancho:
        return texto
    while texto and c.stringWidth(texto + "…", fuente, tamanio) > ancho:
        texto = texto[:-1]
    return texto + "…"


def generar_pdf(datos):
    salida = BytesIO()
    c = CanvasNumerado(salida, pagesize=A4, pageCompression=0)
    c.setTitle(f"Itinerario {datos['ciudad']}")
    c.setAuthor("Voyage")

    def pie():
        c.setFont("Helvetica", 8.5)
        c.setFillColor(SUAVE)
        c.drawString(MARGEN, 28, "Generado con Voyage Premium · voyage.app")

    def encabezado():
        c.setFillColor(BORDO)
        c.rect(0, ALTO - 150, ANCHO, 150, stroke=0, fill=1)
        c.setFillColor(CLARO)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(MARGEN, ALTO - 40, "Voyage")
        c.setFont("Helvetica", 9)
        c.drawRightString(ANCHO - MARGEN, ALTO - 40, "ITINERARIO DE VIAJE")
        c.setFont("Times-Bold", 26)
        c.drawString(MARGEN, ALTO - 85, datos["ciudad"])
        c.setFont("Helvetica", 11)
        c.drawString(MARGEN, ALTO - 106, datos["fechas"])
        c.drawString(MARGEN, ALTO - 124, f"{datos['nombre']} · {datos['tipo']}")
        y = ALTO - 175
        resumen = [(datos["cantidad_dias"], "Duración"), (datos["cantidad_actividades"], "Actividades"), (datos["distancia"], "A pie")]
        ancho_caja = (ANCHO - 2 * MARGEN - 20) / 3
        for i, (valor, etiqueta) in enumerate(resumen):
            x = MARGEN + i * (ancho_caja + 10)
            c.setFillColor(TARJETA)
            c.setStrokeColor(BORDE)
            c.roundRect(x, y - 46, ancho_caja, 50, 8, stroke=1, fill=1)
            c.setFillColor(TEXTO)
            c.setFont("Helvetica-Bold", 15)
            c.drawString(x + 12, y - 18, str(valor))
            c.setFillColor(SUAVE)
            c.setFont("Helvetica", 9)
            c.drawString(x + 12, y - 36, etiqueta)
        return y - 74

    y = encabezado()
    col_hora, col_actividad, col_categoria = MARGEN + 8, MARGEN + 70, MARGEN + 340
    for dia in datos["dias"]:
        alto_dia = 54 + FILA * len(dia["actividades"])
        if y - min(alto_dia, 120) < 56:
            pie()
            c.showPage()
            y = ALTO - 56
        c.setFillColor(BORDO)
        c.setFont("Helvetica-Bold", 12.5)
        c.drawString(MARGEN, y, dia["titulo"])
        y -= 20
        c.setFillColor(TARJETA)
        c.rect(MARGEN, y - 6, ANCHO - 2 * MARGEN, 18, stroke=0, fill=1)
        c.setFillColor(SUAVE)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(col_hora, y, "HORA")
        c.drawString(col_actividad, y, "ACTIVIDAD")
        c.drawString(col_categoria, y, "CATEGORÍA")
        y -= FILA
        for a in dia["actividades"]:
            if y < 60:
                pie()
                c.showPage()
                y = ALTO - 56
            c.setFillColor(TEXTO)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(col_hora, y, a["hora"])
            c.setFont("Helvetica", 10)
            c.drawString(col_actividad, y, recortar(a["nombre"], "Helvetica", 10, col_categoria - col_actividad - 12, c))
            c.setFillColor(SUAVE)
            c.drawString(col_categoria, y, recortar(a["categoria"], "Helvetica", 10, ANCHO - MARGEN - col_categoria, c))
            c.setStrokeColor(BORDE)
            c.line(MARGEN, y - 7, ANCHO - MARGEN, y - 7)
            y -= FILA
        y -= 16
    pie()
    c.save()
    return salida.getvalue()