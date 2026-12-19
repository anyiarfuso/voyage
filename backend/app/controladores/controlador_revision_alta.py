import re
from datetime import date, datetime, timedelta

from app.persistencia.solicitud_alta_dao import SolicitudAltaDao
from app.servicios_externos.servicio_correo import ErrorCorreo, ServicioCorreo
from app.servicios_externos.servicio_pago import ServicioPago

ESTADOS = ["Pendiente de revisión", "Aprobada", "Rechazada"]
LARGO_MAXIMO_MOTIVO = 500


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorRevisionAlta:

    def __init__(self):
        self.solicitud_dao = SolicitudAltaDao()
        self.servicio_pago = ServicioPago()
        self.servicio_correo = ServicioCorreo()

    def listar_solicitudes(self, estado, texto):
        if estado not in ESTADOS:
            estado = "Pendiente de revisión"
        texto = (texto or "").strip()[:100]
        solicitudes = self.solicitud_dao.listar(estado, texto)
        respuesta = {
            "estado": estado,
            "solicitudes": [self.resumen(s) for s in solicitudes],
            "pendientes": self.solicitud_dao.contar_pendientes(),
            "mensaje": None,
        }
        if not solicitudes:
            if texto:
                respuesta["mensaje"] = "No hay solicitudes que coincidan con la búsqueda"
            elif estado == "Pendiente de revisión":
                respuesta["mensaje"] = "No hay solicitudes pendientes de revisión"
            else:
                respuesta["mensaje"] = f"No hay solicitudes en estado {estado.lower()}"
        return respuesta

    def ver_solicitud(self, cuit):
        solicitud = self.buscar(cuit)
        return self.detalle(solicitud)

    def aprobar(self, cuit, id_admin):
        solicitud = self.buscar(cuit)
        self.verificar_pendiente(solicitud)
        hoy = date.today()
        vencimiento = hoy + timedelta(days=solicitud["duracion"])
        if not self.solicitud_dao.registrar_revision(solicitud, id_admin, datetime.now(), "Aprobada", None, hoy, vencimiento):
            raise ErrorCasoDeUso("revisada", "La solicitud ya fue revisada")
        self.avisar_comercio(solicitud, "Aprobada")
        return {
            "resultado": "Aprobada",
            "mensaje": f"Aprobaste el alta de {solicitud['razon_social']}",
            "fecha_vencimiento": vencimiento,
        }

    def rechazar(self, cuit, id_admin, motivo):
        solicitud = self.buscar(cuit)
        self.verificar_pendiente(solicitud)
        motivo = " ".join((motivo or "").split())
        if not motivo:
            raise ErrorCasoDeUso("3.a.1.a", "El motivo de rechazo es obligatorio")
        if len(motivo) > LARGO_MAXIMO_MOTIVO:
            raise ErrorCasoDeUso("3.a.1.a", f"El motivo puede tener hasta {LARGO_MAXIMO_MOTIVO} caracteres")
        if not self.solicitud_dao.registrar_revision(solicitud, id_admin, datetime.now(), "Rechazada", motivo, None, None):
            raise ErrorCasoDeUso("revisada", "La solicitud ya fue revisada")

        respuesta_mp = self.servicio_pago.reintegrar(solicitud["id_transaccion_mp"], solicitud["importe"])
        if respuesta_mp["estado_pago"] != "Reintegrado":
            self.solicitud_dao.actualizar_pago(solicitud, "Reintegro pendiente")
            return {
                "resultado": "Rechazada",
                "estado_pago": "Reintegro pendiente",
                "mensaje": "Rechazaste la solicitud, pero Mercado Pago informó un error en el reintegro. El pago quedó como reintegro pendiente",
            }
        self.solicitud_dao.actualizar_pago(solicitud, "Reintegrado")
        self.avisar_comercio(solicitud, "Rechazada", motivo)
        return {
            "resultado": "Rechazada",
            "estado_pago": "Reintegrado",
            "mensaje": f"Rechazaste el alta de {solicitud['razon_social']} y se reintegró el pago",
        }

    def buscar(self, cuit):
        if not re.fullmatch(r"\d{2}-\d{8}-\d", cuit or ""):
            raise ErrorCasoDeUso("solicitud", "La solicitud no existe")
        solicitud = self.solicitud_dao.get_solicitud(cuit)
        if solicitud is None:
            raise ErrorCasoDeUso("solicitud", "La solicitud no existe")
        return solicitud

    def verificar_pendiente(self, solicitud):
        if solicitud["estado_solicitud"] != "Pendiente de revisión":
            raise ErrorCasoDeUso("revisada", "La solicitud ya fue revisada")

    def avisar_comercio(self, solicitud, resultado, motivo=None):
        mensaje = f"{solicitud['razon_social']}: {resultado}"
        if motivo:
            mensaje += f". Motivo: {motivo}"
        self.solicitud_dao.notificar_comercio(
            solicitud["id_responsable"], f"Solicitud de alta {resultado.lower()}", mensaje, datetime.now()
        )
        try:
            self.servicio_correo.enviar_resultado_alta(
                solicitud["mail_responsable"], solicitud["responsable"], solicitud["razon_social"], resultado, motivo
            )
        except ErrorCorreo:
            pass

    def resumen(self, s):
        return {
            "cuit": s["cuit"],
            "razon_social": s["razon_social"],
            "nombre_local": s["nombre_local"],
            "nombre_categoria_com": s["nombre_categoria_com"],
            "nombre_plan": s["nombre_plan"],
            "precio": s["precio"],
            "duracion": s["duracion"],
            "estado_pago": s["estado_pago"],
            "fecha_aceptacion_contrato": s["fecha_aceptacion_contrato"],
            "estado_solicitud": s["estado_solicitud"],
        }

    def detalle(self, s):
        return {
            **self.resumen(s),
            "direccion_fisica": s["direccion_fisica"],
            "nombre_ciudad": s["nombre_ciudad"],
            "latitud": s["latitud"],
            "longitud": s["longitud"],
            "responsable": s["responsable"],
            "telefono": s["telefono"],
            "mail_facturacion": s["mail_facturacion"],
            "acepta_contrato": s["fecha_aceptacion_contrato"] is not None,
            "fecha_revision": s["fecha_revision"],
            "motivo_rechazo": s["motivo_rechazo"],
        }