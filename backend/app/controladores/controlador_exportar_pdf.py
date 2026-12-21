import re
import unicodedata

from app.controladores.controlador_modificar_itinerario import (
    ControladorModificarItinerario, ErrorCasoDeUso, a_minutos, a_texto,
)
from app.pdf_itinerario import generar_pdf
from app.persistencia.exportar_pdf_dao import ExportarPdfDao

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


def fechas_largas(inicio, fin):
    if inicio.year == fin.year and inicio.month == fin.month:
        return f"{inicio.day} al {fin.day} de {MESES[fin.month - 1]} de {fin.year}"
    if inicio.year == fin.year:
        return f"{inicio.day} de {MESES[inicio.month - 1]} al {fin.day} de {MESES[fin.month - 1]} de {fin.year}"
    return f"{inicio.day} de {MESES[inicio.month - 1]} de {inicio.year} al {fin.day} de {MESES[fin.month - 1]} de {fin.year}"


def distancia_texto(km):
    if km < 1:
        return f"{round(km * 1000)} m"
    return f"{round(km, 1)} km".replace(".", ",")


class ControladorExportarPdf(ControladorModificarItinerario):

    def __init__(self):
        super().__init__()
        self.pdf_dao = ExportarPdfDao()

    def exportar(self, id_usuario, id_itinerario):
        itinerario = self.itinerario_visible(id_usuario, id_itinerario)
        if not self.pdf_dao.tiene_premium(id_usuario):
            raise ErrorCasoDeUso("1.a", "Exportar a PDF es una funcionalidad Premium",
                                 ["Iniciar prueba gratuita", "Contratar Plan Premium"])
        dias = self.itinerario_dao.get_dias(id_itinerario)
        if itinerario["estado"] != "Confirmado" or not dias:
            raise ErrorCasoDeUso("precondicion", "El itinerario todavía no está confirmado")
        datos = {
            "ciudad": itinerario["nombre_ciudad"],
            "fechas": fechas_largas(itinerario["fecha_inicio"], itinerario["fecha_fin"]),
            "nombre": self.pdf_dao.get_nombre(id_usuario),
            "tipo": "Grupal" if itinerario["id_grupo"] is not None else "Individual",
            "cantidad_dias": f"{len(dias)} {'día' if len(dias) == 1 else 'días'}",
            "cantidad_actividades": sum(len(d["actividades"]) for d in dias),
            "distancia": distancia_texto(sum(float(d["distancia_total_recorrida"]) for d in dias)),
            "dias": [
                {
                    "titulo": f"Día {d['dia']} · {DIAS[d['fecha'].weekday()]} {d['fecha'].day}",
                    "actividades": [
                        {
                            "hora": a_texto(a_minutos(a["hora_inicio_prevista"])),
                            "nombre": a["nombre"],
                            "categoria": a["nombre_categoria"] + (" · en votación" if a["estado"] == "En votación" else ""),
                        }
                        for a in d["actividades"]
                    ],
                }
                for d in dias
            ],
        }
        ciudad = unicodedata.normalize("NFKD", itinerario["nombre_ciudad"]).encode("ascii", "ignore").decode()
        nombre_archivo = "itinerario-" + (re.sub(r"[^a-z0-9]+", "-", ciudad.lower()).strip("-") or "voyage") + ".pdf"
        return generar_pdf(datos), nombre_archivo