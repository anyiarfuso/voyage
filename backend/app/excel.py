from io import BytesIO

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

BORDO = "4E1A1C"
CREMA = "E2D5B5"
TARJETA = "F5EFE3"
CLARO = "FBF8F2"
BORDE = "D3C2A0"
SUAVE = "6E5A4C"
MOSTAZA = "B07A1E"
VERDE = "5F7A4A"
SERIES = [BORDO, MOSTAZA, VERDE, "8A7A68", "B5654F"]
ANCHO_MINIMO = 12
ANCHO_MAXIMO = 55
ALTO_FILA = 20
LETRA = "Calibri"

linea = Side(style="thin", color=BORDE)


def escribir(hoja, fila, columna, valor):
    celda = hoja.cell(row=fila, column=columna, value=valor)
    if isinstance(valor, str):
        celda.data_type = "s"
    return celda


def largo_visible(valor, formato):
    if isinstance(valor, (int, float)) and formato:
        if "US$" in formato:
            return len(f"US$ {valor:,.2f}")
        if "%" in formato:
            return len(f"{valor}%")
        if "0.000000" in formato:
            return 11
        return len(f"{valor:,}")
    return len(str(valor)) if valor is not None else 0


def agregar_hoja(libro, titulo, encabezados, filas, formatos=None, subtitulo=None, totales=None,
                 grafico=None, mapa_calor=False, anchos=None):
    formatos = formatos or {}
    hoja = libro.create_sheet(titulo[:31])
    hoja.sheet_view.showGridLines = False
    hoja.sheet_properties.tabColor = BORDO
    escribir(hoja, 1, 1, titulo).font = Font(name=LETRA, bold=True, size=15, color=BORDO)
    hoja.row_dimensions[1].height = 26
    fila_encabezado = 3
    if subtitulo:
        escribir(hoja, 2, 1, subtitulo).font = Font(name=LETRA, italic=True, size=10, color=SUAVE)
    for col, texto in enumerate(encabezados, start=1):
        celda = escribir(hoja, fila_encabezado, col, texto)
        celda.font = Font(name=LETRA, bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor=BORDO)
        celda.alignment = Alignment(horizontal="left" if col == 1 else "center", vertical="center", wrap_text=True)
    hoja.row_dimensions[fila_encabezado].height = 30
    primera = fila_encabezado + 1
    for i, fila in enumerate(filas):
        numero = primera + i
        hoja.row_dimensions[numero].height = ALTO_FILA
        for col, valor in enumerate(fila, start=1):
            celda = escribir(hoja, numero, col, valor)
            celda.font = Font(name=LETRA, size=11)
            celda.border = Border(bottom=linea)
            if i % 2:
                celda.fill = PatternFill("solid", fgColor=CLARO)
            if formatos.get(col):
                celda.number_format = formatos[col]
            numerico = isinstance(valor, (int, float))
            celda.alignment = Alignment(horizontal=("center" if mapa_calor else "right") if numerico else "left",
                                        vertical="center", wrap_text=not numerico and col > 1)
    ultima = primera + len(filas) - 1
    if totales and filas:
        fila_total = ultima + 1
        escribir(hoja, fila_total, 1, "Total").font = Font(name=LETRA, bold=True, color=BORDO)
        for col in range(1, len(encabezados) + 1):
            celda = hoja.cell(row=fila_total, column=col)
            celda.fill = PatternFill("solid", fgColor=CREMA)
            celda.border = Border(top=Side(style="medium", color=BORDO))
            if col in totales:
                letra = get_column_letter(col)
                celda.value = f"=SUM({letra}{primera}:{letra}{ultima})"
                celda.font = Font(name=LETRA, bold=True, color=BORDO)
                celda.number_format = formatos.get(col, "#,##0")
                celda.alignment = Alignment(horizontal="right", vertical="center")
        hoja.row_dimensions[fila_total].height = 22
    for col, texto in enumerate(encabezados, start=1):
        if anchos and anchos.get(col):
            ancho = anchos[col]
        else:
            largos = [largo_visible(f[col - 1], formatos.get(col)) for f in filas if col - 1 < len(f)]
            ancho = max([len(str(texto)) + 2] + [l + 3 for l in largos])
        hoja.column_dimensions[get_column_letter(col)].width = max(ANCHO_MINIMO, min(ANCHO_MAXIMO, ancho))
    if filas:
        hoja.auto_filter.ref = f"A{fila_encabezado}:{get_column_letter(len(encabezados))}{ultima}"
    hoja.freeze_panes = hoja.cell(row=primera, column=2)
    if mapa_calor and filas:
        rango = f"B{primera}:{get_column_letter(len(encabezados) - 1)}{ultima}"
        hoja.conditional_formatting.add(rango, ColorScaleRule(start_type="min", start_color="FBF8F2",
                                                              mid_type="percentile", mid_value=50, mid_color="E6C98E",
                                                              end_type="max", end_color="9B3B3B"))
    if grafico and filas:
        agregar_grafico(hoja, grafico, fila_encabezado, primera, ultima, len(encabezados))
    hoja.page_setup.orientation = "landscape"
    hoja.page_setup.fitToWidth = 1
    hoja.sheet_properties.pageSetUpPr.fitToPage = True
    return hoja


def agregar_grafico(hoja, config, fila_encabezado, primera, ultima, columnas):
    if config["tipo"] == "lineas":
        grafico = LineChart()
    else:
        grafico = BarChart()
        grafico.type = "col"
        grafico.gapWidth = 60
        if config.get("apilado"):
            grafico.grouping = "stacked"
            grafico.overlap = 100
    grafico.title = config["titulo"]
    grafico.style = 2
    grafico.height = 8.5
    grafico.width = 17
    grafico.y_axis.majorGridlines = None
    grafico.legend.position = "b"
    if len(config["columnas"]) == 1:
        grafico.legend = None
    for n, col in enumerate(config["columnas"]):
        datos = Reference(hoja, min_col=col, min_row=fila_encabezado, max_row=ultima)
        grafico.add_data(datos, titles_from_data=True)
        serie = grafico.series[n]
        color = SERIES[n % len(SERIES)]
        if config["tipo"] == "lineas":
            serie.graphicalProperties.line.solidFill = color
            serie.graphicalProperties.line.width = 28000
            serie.smooth = True
        else:
            serie.graphicalProperties.solidFill = color
            serie.graphicalProperties.line.solidFill = color
    grafico.set_categories(Reference(hoja, min_col=1, min_row=primera, max_row=ultima))
    hoja.add_chart(grafico, f"{get_column_letter(columnas + 2)}{fila_encabezado}")


def agregar_datos(libro, titulo, tabla, encabezados, filas, formatos=None, descripcion=None):
    formatos = formatos or {}
    hoja = libro.create_sheet(titulo[:31])
    hoja.sheet_properties.tabColor = MOSTAZA
    for col, texto in enumerate(encabezados, start=1):
        celda = escribir(hoja, 1, col, texto)
        celda.font = Font(name=LETRA, bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor=BORDO)
    for i, fila in enumerate(filas, start=2):
        for col, valor in enumerate(fila, start=1):
            celda = escribir(hoja, i, col, valor)
            if formatos.get(col):
                celda.number_format = formatos[col]
    for col, texto in enumerate(encabezados, start=1):
        largos = [largo_visible(f[col - 1], formatos.get(col)) for f in filas[:500]]
        if "dd/mm/yyyy hh:mm" == formatos.get(col):
            largos = [16]
        elif "dd/mm/yyyy" == formatos.get(col):
            largos = [10]
        ancho = max([len(texto) + 4] + [l + 2 for l in largos])
        hoja.column_dimensions[get_column_letter(col)].width = max(ANCHO_MINIMO, min(ANCHO_MAXIMO, ancho))
    hoja.freeze_panes = "A2"
    if filas:
        rango = f"A1:{get_column_letter(len(encabezados))}{len(filas) + 1}"
        objeto = Table(displayName=tabla, ref=rango)
        objeto.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
        hoja.add_table(objeto)
    else:
        escribir(hoja, 2, 1, "Sin datos en este período").font = Font(name=LETRA, italic=True, color=SUAVE)
    return hoja


def tarjeta(hoja, fila, columna, titulo, valor, detalle, formato):
    for f in range(fila, fila + 3):
        hoja.merge_cells(start_row=f, start_column=columna, end_row=f, end_column=columna + 1)
        for c in (columna, columna + 1):
            celda = hoja.cell(row=f, column=c)
            celda.fill = PatternFill("solid", fgColor=TARJETA)
            celda.border = Border(left=linea if c == columna else None, right=linea if c == columna + 1 else None,
                                  top=linea if f == fila else None, bottom=linea if f == fila + 2 else None)
    escribir(hoja, fila, columna, titulo).font = Font(name=LETRA, size=10, bold=True, color=SUAVE)
    celda = escribir(hoja, fila + 1, columna, valor)
    celda.font = Font(name=LETRA, size=20, bold=True, color=BORDO)
    if formato:
        celda.number_format = formato
    escribir(hoja, fila + 2, columna, detalle or "").font = Font(name=LETRA, size=10, color=SUAVE)
    hoja.cell(row=fila, column=columna).alignment = Alignment(vertical="bottom", indent=1)
    hoja.cell(row=fila + 1, column=columna).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    hoja.cell(row=fila + 2, column=columna).alignment = Alignment(vertical="top", wrap_text=True, indent=1)
AVISO_DATOS = ("Una fila por registro, como Tabla de Excel: listas para tablas dinámicas, Power BI o pandas. "
               "Los viajeros aparecen con un código anónimo.")

def armar_libro(titulo, periodo, generado, tarjetas, hojas, notas=None, datos=None, titulo_datos="Datos para analizar",
                aviso_datos=AVISO_DATOS):
    libro = Workbook()
    portada = libro.active
    portada.title = "Resumen"
    portada.sheet_view.showGridLines = False
    portada.sheet_properties.tabColor = MOSTAZA
    portada.merge_cells("A1:H1")
    banner = escribir(portada, 1, 1, "Voyage")
    banner.font = Font(name="Georgia", bold=True, size=24, color=CREMA)
    banner.alignment = Alignment(vertical="center", indent=1)
    portada.merge_cells("A2:H2")
    subtitulo = escribir(portada, 2, 1, titulo)
    subtitulo.font = Font(name=LETRA, bold=True, size=13, color=CREMA)
    subtitulo.alignment = Alignment(vertical="top", indent=1)
    for fila in (1, 2):
        for col in range(1, 9):
            portada.cell(row=fila, column=col).fill = PatternFill("solid", fgColor=BORDO)
    portada.row_dimensions[1].height = 40
    portada.row_dimensions[2].height = 26
    escribir(portada, 4, 1, f"Período: {periodo}").font = Font(name=LETRA, size=11, color=SUAVE)
    escribir(portada, 5, 1, f"Generado: {generado}").font = Font(name=LETRA, size=11, color=SUAVE)
    for col in range(1, 9):
        portada.column_dimensions[get_column_letter(col)].width = 3 if col in (3, 6) else 19
    fila = 7
    for i, (nombre, valor, detalle, formato) in enumerate(tarjetas):
        columna = (1, 4, 7)[i % 3]
        if i and i % 3 == 0:
            fila += 4
        tarjeta(portada, fila, columna, nombre, valor, detalle, formato)
        portada.row_dimensions[fila].height = 20
        portada.row_dimensions[fila + 1].height = 32
        portada.row_dimensions[fila + 2].height = 30
    fila += 3
    if hojas:
        fila += 2
        escribir(portada, fila, 1, "Contenido del libro").font = Font(name=LETRA, bold=True, size=12, color=BORDO)
    for hoja in hojas:
        fila += 1
        celda = escribir(portada, fila, 1, f"→  {hoja['titulo']}")
        celda.hyperlink = f"#'{hoja['titulo'][:31]}'!A1"
        celda.font = Font(name=LETRA, size=11, color=BORDO, underline="single")
        if hoja.get("subtitulo"):
            portada.merge_cells(start_row=fila, start_column=4, end_row=fila, end_column=8)
            escribir(portada, fila, 4, hoja["subtitulo"]).font = Font(name=LETRA, size=10, color=SUAVE)
    if datos:
        fila += 2
        escribir(portada, fila, 1, titulo_datos).font = Font(name=LETRA, bold=True, size=12, color=BORDO)
        fila += 1
        portada.merge_cells(start_row=fila, start_column=1, end_row=fila, end_column=8)
        aviso = escribir(portada, fila, 1, aviso_datos)
        aviso.font = Font(name=LETRA, size=10, color=SUAVE)
        aviso.alignment = Alignment(wrap_text=True, vertical="top")
        portada.row_dimensions[fila].height = 28
        for dato in datos:
            fila += 1
            celda = escribir(portada, fila, 1, f"→  {dato['titulo']}")
            celda.hyperlink = f"#'{dato['titulo'][:31]}'!A1"
            celda.font = Font(name=LETRA, size=11, color=BORDO, underline="single")
            if dato.get("descripcion"):
                portada.merge_cells(start_row=fila, start_column=4, end_row=fila, end_column=8)
                escribir(portada, fila, 4, dato["descripcion"]).font = Font(name=LETRA, size=10, color=SUAVE)
    for nota in notas or []:
        fila += 2
        portada.merge_cells(start_row=fila, start_column=1, end_row=fila, end_column=8)
        celda = escribir(portada, fila, 1, nota)
        celda.font = Font(name=LETRA, size=10, italic=True, color=SUAVE)
        celda.alignment = Alignment(wrap_text=True, vertical="top")
        portada.row_dimensions[fila].height = 30
    portada.page_setup.orientation = "landscape"
    portada.page_setup.fitToWidth = 1
    portada.sheet_properties.pageSetUpPr.fitToPage = True
    for hoja in hojas:
        agregar_hoja(libro, **hoja)
    for dato in datos or []:
        agregar_datos(libro, **dato)
    salida = BytesIO()
    libro.save(salida)
    return salida.getvalue()