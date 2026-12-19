import os
import uuid
from datetime import datetime

from app import config
from app.persistencia.soporte_dao import SoporteDao
from app.utilidades import limpiar_imagen

MOTIVOS = [
    "Problema con una promoción",
    "Problema con mi itinerario",
    "Problema con un pago",
    "Mi cuenta",
    "Otro",
]
LARGO_MAXIMO_MENSAJE = 1000
TIPOS_IMAGEN = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
TAMANIO_MAXIMO_ADJUNTO = 5 * 1024 * 1024


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorSoporte:

    def __init__(self):
        self.soporte_dao = SoporteDao()

    def obtener_formulario(self, id_usuario):
        return {"motivos": MOTIVOS, "mail": self.soporte_dao.get_mail(id_usuario)["mail"]}

    def enviar_consulta(self, id_usuario, motivo, mensaje, tipo_adjunto=None, contenido_adjunto=None):
        mensaje = (mensaje or "").strip()
        faltantes = []
        if motivo not in MOTIVOS:
            faltantes.append("Motivo")
        if not mensaje or len(mensaje) > LARGO_MAXIMO_MENSAJE:
            faltantes.append("Mensaje")
        if faltantes:
            raise ErrorCasoDeUso("2.a", "Datos obligatorios incompletos", faltantes)

        adjunto = None
        if contenido_adjunto:
            if tipo_adjunto not in TIPOS_IMAGEN or len(contenido_adjunto) > TAMANIO_MAXIMO_ADJUNTO:
                raise ErrorCasoDeUso("2.b", "Formato de imagen inválido")
            os.makedirs(config.CARPETA_ADJUNTOS, exist_ok=True)
            imagen = limpiar_imagen(contenido_adjunto)
            if imagen is None:
                raise ErrorCasoDeUso("2.b", "Formato de imagen inválido")
            contenido_adjunto, extension = imagen
            adjunto = f"{uuid.uuid4().hex}.{extension}"
            with open(os.path.join(config.CARPETA_ADJUNTOS, adjunto), "wb") as archivo:
                archivo.write(contenido_adjunto)

        usuario = self.soporte_dao.get_mail(id_usuario)
        self.soporte_dao.registrar_consulta(
            id_usuario, motivo, mensaje, adjunto, datetime.now(),
            "Nueva consulta de soporte", f"{usuario['nombre_completo']}: {motivo}",
        )
        return {"mensaje": "Te respondemos en menos de 24 horas", "mail": usuario["mail"]}