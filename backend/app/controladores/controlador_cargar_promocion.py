from datetime import date

from app.persistencia.promocion_dao import PromocionDao

TIPOS_BENEFICIO = ["Porcentaje", "2x1", "Monto fijo"]
PORCENTAJES_SUGERIDOS = [10, 15, 20, 25]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorCargarPromocion:

    def __init__(self):
        self.promocion_dao = PromocionDao()

    def ver_formulario(self, id_usuario):
        comercio = self.verificar_comercio(id_usuario)
        return {
            "razon_social": comercio["razon_social"],
            "nombre_local": comercio["nombre_local"],
            "tipos_beneficio": TIPOS_BENEFICIO,
            "porcentajes_sugeridos": PORCENTAJES_SUGERIDOS,
            "dias": DIAS,
        }

    def publicar(self, id_usuario, datos):
        comercio = self.verificar_comercio(id_usuario)
        tipo = datos["tipo_beneficio"]
        if tipo not in TIPOS_BENEFICIO:
            raise ErrorCasoDeUso("4.a", "Datos obligatorios incompletos", ["Tipo de beneficio"])

        titulo = " ".join((datos["titulo_promo"] or "").split())
        descripcion = " ".join((datos["descripcion"] or "").split())
        dias = [d for d in DIAS if d in (datos["dias_validos"] or [])]

        faltantes = []
        if not titulo:
            faltantes.append("Título")
        if tipo == "Porcentaje":
            if not descripcion:
                faltantes.append("Descripción")
            if datos["porcentaje_descuento"] is None:
                faltantes.append("Descuento")
        if tipo == "2x1":
            if not descripcion:
                faltantes.append("Producto o servicio incluido")
            if not dias:
                faltantes.append("Días válidos")
        if tipo == "Monto fijo":
            if datos["monto_descuento"] is None:
                faltantes.append("Monto de descuento")
            if datos["compra_minima"] is None:
                faltantes.append("Compra mínima")
            if not descripcion:
                faltantes.append("Descripción")
        if datos["fecha_inicio"] is None:
            faltantes.append("Desde")
        if datos["fecha_fin"] is None:
            faltantes.append("Hasta")
        if not datos["cantidad_max_canjes"] or datos["cantidad_max_canjes"] < 1:
            faltantes.append("Cantidad máxima de canjes")
        if faltantes:
            raise ErrorCasoDeUso("4.a", "Datos obligatorios incompletos", faltantes)

        hoy = date.today()
        if datos["fecha_inicio"] < hoy or datos["fecha_fin"] < datos["fecha_inicio"]:
            raise ErrorCasoDeUso("4.b", "Fechas inválidas")

        if tipo == "Porcentaje" and not 1 <= datos["porcentaje_descuento"] <= 100:
            raise ErrorCasoDeUso("4.c", "Descuento inválido", ["El porcentaje tiene que estar entre 1 y 100"])
        if tipo == "Monto fijo":
            if datos["monto_descuento"] <= 0:
                raise ErrorCasoDeUso("4.c", "Descuento inválido", ["El monto de descuento tiene que ser mayor a cero"])
            if datos["monto_descuento"] >= datos["compra_minima"]:
                raise ErrorCasoDeUso("4.c", "Descuento inválido", ["El monto de descuento tiene que ser menor a la compra mínima"])

        estado = "Programada" if datos["fecha_inicio"] > hoy else "Activa"
        promocion = {
            "titulo_promo": titulo,
            "descripcion": descripcion or None,
            "tipo_beneficio": tipo,
            "porcentaje_descuento": datos["porcentaje_descuento"] if tipo == "Porcentaje" else None,
            "monto_descuento": datos["monto_descuento"] if tipo == "Monto fijo" else None,
            "compra_minima": datos["compra_minima"] if tipo == "Monto fijo" else None,
            "dias_validos": ",".join(dias) if tipo == "2x1" else None,
            "fecha_inicio": datos["fecha_inicio"],
            "fecha_fin": datos["fecha_fin"],
            "cantidad_max_canjes": datos["cantidad_max_canjes"],
            "estado": estado,
        }
        id_promocion = self.promocion_dao.registrar(comercio["cuit"], promocion)
        if estado == "Programada":
            mensaje = f"La promoción se publicará el {datos['fecha_inicio'].strftime('%d/%m/%Y')}"
        else:
            mensaje = "La promoción está publicada"
        return {
            "id_promocion": id_promocion,
            "titulo_promo": titulo,
            "estado": estado,
            "fecha_inicio": datos["fecha_inicio"],
            "mensaje": mensaje,
        }

    def verificar_comercio(self, id_usuario):
        comercio = self.promocion_dao.get_comercio(id_usuario)
        if comercio is None:
            raise ErrorCasoDeUso("comercio", "Todavía no registraste tu comercio")
        if comercio["estado_solicitud"] != "Aprobada":
            raise ErrorCasoDeUso("aprobacion", "Tu solicitud de alta todavía no fue aprobada")
        if comercio["estado_suscripcion"] != "Activa" or (
            comercio["vencimiento_suscripcion"] is not None and comercio["vencimiento_suscripcion"] < date.today()
        ):
            raise ErrorCasoDeUso(
                "1.a", "Suscripción no activa",
                ["Regularizá el pago de la suscripción comercial para cargar promociones"],
            )
        return comercio