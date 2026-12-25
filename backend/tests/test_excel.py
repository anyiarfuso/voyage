from io import BytesIO

from openpyxl import load_workbook

from app.excel import armar_libro
from app.exportar_excel import para_archivo
from tests.test_canjes import con_promocion

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def abrir(respuesta):
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.headers["content-type"] == XLSX
    assert respuesta.headers["cache-control"] == "no-store"
    return load_workbook(BytesIO(respuesta.content))


def test_excel_del_panel_admin(cliente, entrar):
    assert cliente.get("/admin/panel/excel").status_code == 401
    assert cliente.get("/admin/panel/excel", headers=entrar("ana@voyage.test")).status_code == 403
    respuesta = cliente.get("/admin/panel/excel", headers=entrar("andres@voyage.test"), params={"periodo": "mes"})
    libro = abrir(respuesta)
    assert 'filename="panel-voyage-' in respuesta.headers["content-disposition"]
    assert libro.sheetnames[:3] == ["Resumen", "Ingresos por mes", "Planes vendidos"]
    assert libro["Resumen"]["A1"].value == "Voyage"
    assert libro["Resumen"]["A7"].value == "Usuarios activos"
    ingresos = libro["Ingresos por mes"]
    assert ingresos["A3"].value == "Mes" and ingresos.max_row == 10
    assert ingresos["A10"].value == "Total" and ingresos["E10"].value == "=SUM(E4:E9)"
    assert len(ingresos._charts) == 1
    assert libro.sheetnames[-2:] == ["Datos - Pagos", "Datos - Canjes"]
    assert libro["Datos - Pagos"]["A1"].value == "Fecha y hora"
    assert cliente.get("/admin/panel/excel", headers=entrar("andres@voyage.test"), params={"periodo": "anio"}).status_code == 422


def test_excel_de_metricas_del_comercio(cliente, entrar, bd):
    cabecera, _ = con_promocion(cliente, entrar, bd)
    assert cliente.get("/comercios/metricas/excel", headers=entrar("andres@voyage.test")).status_code == 403
    libro = abrir(cliente.get("/comercios/metricas/excel", headers=cabecera, params={"periodo": "30"}))
    assert libro.sheetnames == ["Resumen", "Canjes por mes", "Horas pico", "Datos - Canjes"]
    assert libro["Horas pico"]["A4"].value == "Lunes" and libro["Horas pico"].max_row == 11
    assert libro["Horas pico"].conditional_formatting
    assert cliente.get("/comercios/metricas/excel", headers=cabecera, params={"periodo": "7"}).status_code == 400


def test_excel_del_mapa(cliente, entrar, bd):
    respuesta = cliente.get("/admin/mapa/excel", headers=entrar("andres@voyage.test"), params={"periodo": "todo"})
    libro = abrir(respuesta)
    assert 'filename="mapa-voyage-rosario.xlsx"' in respuesta.headers["content-disposition"]
    lugares = libro["Datos - Lugares"]
    assert lugares["A1"].value == "Lugar" and lugares.max_row == 5 and "Lugares" in lugares.tables
    assert {lugares.cell(row=i, column=1).value for i in range(2, 6)} >= {"Museo Castagnino", "Bar El Cairo"}
    visitas = libro["Datos - Visitas"]
    assert visitas.max_row == 5 and visitas["E2"].value.startswith("Viaje ")
    bd("UPDATE ITINERARIOS SET estado = 'Cancelado'")
    assert cliente.get("/admin/mapa/excel", headers=entrar("andres@voyage.test")).status_code == 404
    assert cliente.get("/admin/mapa/excel", headers=entrar("carla@voyage.test")).status_code == 403


def test_los_textos_no_se_ejecutan_como_formulas():
    contenido = armar_libro("Prueba", "hoy", "ahora", [("Nombre", "=HYPERLINK(\"http://malo\")", None, None)],
                            [{"titulo": "Datos", "encabezados": ["Comercio"], "filas": [["=1+1"], ["+54 341"], [5]]}])
    libro = load_workbook(BytesIO(contenido))
    assert libro["Datos"]["A4"].data_type == "s" and libro["Datos"]["A4"].value == "=1+1"
    assert libro["Resumen"]["A8"].data_type == "s"
    assert libro["Datos"]["A6"].value == 5


def test_los_datos_crudos_no_muestran_a_los_viajeros(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
       "SELECT 'EXCEL-1', 'Utilizado', NOW(), cuit, id_promocion, (SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test') "
       "FROM PROMOCIONES WHERE id_promocion = %s", (id_promocion,))
    libro = abrir(cliente.get("/comercios/metricas/excel", headers=cabecera, params={"periodo": "30"}))
    canjes = libro["Datos - Canjes"]
    assert "Canjes" in canjes.tables
    assert canjes["A1"].value == "Fecha y hora" and canjes.max_row >= 2
    viajero = canjes.cell(row=2, column=6).value
    assert viajero.startswith("Viajero ") and len(viajero) == 14
    contenido = " ".join(str(c.value) for fila in canjes.iter_rows() for c in fila)
    assert "ana@voyage.test" not in contenido and "Ana" not in contenido


def test_nombres_de_archivo_seguros():
    assert para_archivo("Bahía Blanca") == "bahia-blanca"
    assert para_archivo('../"raro"') == "raro"
    assert para_archivo("¿?") == "ciudad"