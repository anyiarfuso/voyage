from datetime import datetime
from decimal import Decimal

from app.persistencia.gasto_dao import GastoDao
from app.persistencia.liquidacion_dao import LiquidacionDao


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


def calcular_pagos(integrantes, pagados):
    restante = {i["id_usuario"]: i["total_pagado"] - i["total_asignado"] for i in integrantes}
    for p in pagados:
        restante[p["id_usuario_deudor"]] = restante.get(p["id_usuario_deudor"], Decimal("0")) + p["monto"]
        restante[p["id_usuario_acreedor"]] = restante.get(p["id_usuario_acreedor"], Decimal("0")) - p["monto"]
    deudores = sorted(([u, -s] for u, s in restante.items() if s < 0), key=lambda d: (-d[1], d[0]))
    acreedores = sorted(([u, s] for u, s in restante.items() if s > 0), key=lambda a: (-a[1], a[0]))
    pagos = []
    i = j = 0
    while i < len(deudores) and j < len(acreedores):
        monto = min(deudores[i][1], acreedores[j][1])
        pagos.append((deudores[i][0], acreedores[j][0], monto))
        deudores[i][1] -= monto
        acreedores[j][1] -= monto
        if deudores[i][1] == 0:
            i += 1
        if acreedores[j][1] == 0:
            j += 1
    return pagos


class ControladorSaldarDeuda:

    def __init__(self):
        self.gasto_dao = GastoDao()
        self.liquidacion_dao = LiquidacionDao()

    def cuentas(self, id_usuario, id_grupo):
        grupo = self.grupo_del_usuario(id_usuario, id_grupo)
        integrantes, liquidaciones = self.liquidacion_dao.calcular_y_registrar(id_grupo, calcular_pagos)
        nombres = {i["id_usuario"]: i["nombre_completo"] for i in integrantes}
        visibles = [l for l in liquidaciones if l["estado"] == "Pagado" or l["monto"] > 0]
        visibles.sort(key=lambda l: (l["estado"] != "Pendiente", -l["monto"], l["id_liquidacion"]))
        pendientes = [l for l in visibles if l["estado"] == "Pendiente"]
        balances = sorted(integrantes, key=lambda i: (-(i["total_pagado"] - i["total_asignado"]), i["nombre_completo"]))
        return {
            "nombre_grupo": grupo["nombre_grupo"],
            "a_mano": not pendientes,
            "mensaje": "El grupo está a mano" if not pendientes else None,
            "pendientes": len(pendientes),
            "integrantes": [{
                "id_usuario": i["id_usuario"],
                "nombre_completo": i["nombre_completo"],
                "total_pagado": i["total_pagado"],
                "balance": i["total_pagado"] - i["total_asignado"],
                "es_vos": i["id_usuario"] == id_usuario,
            } for i in balances],
            "pagos": [{
                "id_liquidacion": l["id_liquidacion"],
                "deudor": nombres.get(l["id_usuario_deudor"]),
                "acreedor": nombres.get(l["id_usuario_acreedor"]),
                "monto": l["monto"],
                "estado": l["estado"],
                "fecha_pago": l["fecha_pago"],
                "puedo_marcar": l["estado"] == "Pendiente" and l["id_usuario_acreedor"] == id_usuario,
            } for l in visibles],
        }

    def marcar_pago(self, id_usuario, id_grupo, id_liquidacion):
        self.grupo_del_usuario(id_usuario, id_grupo)
        resultado = self.liquidacion_dao.marcar_pagado(id_grupo, id_liquidacion, id_usuario, datetime.now().replace(microsecond=0))
        if resultado == "inexistente":
            raise ErrorCasoDeUso("liquidacion", "El pago no existe")
        if resultado == "no_acreedor":
            raise ErrorCasoDeUso("acreedor", "Solo quien recibe el pago puede marcarlo como pagado")
        if resultado == "pagado":
            raise ErrorCasoDeUso("pagado", "Ese pago ya estaba marcado como pagado")
        return self.cuentas(id_usuario, id_grupo)

    def grupo_del_usuario(self, id_usuario, id_grupo):
        grupo = self.gasto_dao.get_grupo(id_grupo, id_usuario)
        if grupo is None:
            raise ErrorCasoDeUso("grupo", "El viaje grupal no existe")
        return grupo