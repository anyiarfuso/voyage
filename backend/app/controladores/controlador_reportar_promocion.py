from datetime import datetime

from app.controladores.controlador_canjear_promocion import texto_beneficio
from app.persistencia.reporte_dao import REPORTES_PARA_AVISAR, ReporteDao

MOTIVOS = [
    "El comercio no aceptó el código",
    "El descuento no era el anunciado",
    "El local estaba cerrado",
    "Otro motivo",
]
LARGO_COMENTARIO = 500


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorReportarPromocion:

    def __init__(self):
        self.reporte_dao = ReporteDao()

    def formulario(self, id_usuario, cuit, id_promocion):
        promocion = self.promocion_registrada(cuit, id_promocion)
        self.verificar_no_reportada(self.reporte_dao.get_reporte(id_usuario, cuit, id_promocion))
        return {
            "titulo_promo": promocion["titulo_promo"],
            "nombre_local": promocion["nombre_local"],
            "beneficio": texto_beneficio(promocion),
            "motivos": MOTIVOS,
            "largo_comentario": LARGO_COMENTARIO,
        }

    def enviar(self, id_usuario, cuit, id_promocion, motivo, comentario):
        promocion = self.promocion_registrada(cuit, id_promocion)
        if not motivo:
            raise ErrorCasoDeUso("2.a", "Debe seleccionar un motivo")
        if motivo not in MOTIVOS:
            raise ErrorCasoDeUso("motivo", "El motivo no es válido")
        comentario = (comentario or "").strip() or None
        if comentario is not None and len(comentario) > LARGO_COMENTARIO:
            raise ErrorCasoDeUso("comentario", f"El comentario puede tener hasta {LARGO_COMENTARIO} caracteres")
        resultado, reporte, _ = self.reporte_dao.registrar(
            id_usuario, cuit, id_promocion, motivo, comentario, datetime.now().replace(microsecond=0),
            "Promoción con 3 reportes",
            f"{promocion['titulo_promo']} · {promocion['nombre_local']} llegó a {REPORTES_PARA_AVISAR} reportes",
        )
        if resultado == "existente":
            self.verificar_no_reportada(reporte)
        return {
            "id_reporte": reporte["id_reporte"],
            "motivo": motivo,
            "titulo_promo": promocion["titulo_promo"],
            "nombre_local": promocion["nombre_local"],
            "beneficio": texto_beneficio(promocion),
            "mensaje": "Vamos a revisar el reporte en las próximas 48 horas",
        }

    def promocion_registrada(self, cuit, id_promocion):
        promocion = self.reporte_dao.get_promocion(cuit, id_promocion)
        if promocion is None or promocion["estado_solicitud"] != "Aprobada":
            raise ErrorCasoDeUso("promocion", "La promoción no existe")
        return promocion

    def verificar_no_reportada(self, reporte):
        if reporte is not None:
            raise ErrorCasoDeUso(
                "1.a", "Ya reportaste esta promoción",
                {"id_reporte": reporte["id_reporte"], "estado": reporte["estado"]},
            )