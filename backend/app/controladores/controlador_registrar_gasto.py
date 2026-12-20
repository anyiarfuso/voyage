from datetime import date
from decimal import ROUND_DOWN, Decimal

from app.persistencia.gasto_dao import GastoDao

CATEGORIAS = ["Comida", "Alojamiento", "Transporte", "Otro"]
MODOS = ["Igual", "Montos"]
FILTROS = ["Todos", "Míos"]
CENTAVO = Decimal("0.01")


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


def dividir_igual(monto, cantidad):
    parte = (monto / cantidad).quantize(CENTAVO, rounding=ROUND_DOWN)
    sobrante = int((monto - parte * cantidad) / CENTAVO)
    return [parte + CENTAVO if i < sobrante else parte for i in range(cantidad)]


class ControladorRegistrarGasto:

    def __init__(self):
        self.gasto_dao = GastoDao()

    def resumen(self, id_usuario, id_grupo, filtro="Todos"):
        grupo = self.grupo_del_usuario(id_usuario, id_grupo)
        if filtro not in FILTROS:
            raise ErrorCasoDeUso("filtro", "El filtro no es válido")
        integrantes = self.gasto_dao.get_integrantes(id_grupo)
        gastos = self.gasto_dao.get_gastos(id_grupo, id_usuario)
        total = sum((g["monto"] for g in gastos), Decimal("0"))
        pagado = sum((g["monto"] for g in gastos if g["id_usuario_pagador"] == id_usuario), Decimal("0"))
        asignado = sum((g["mi_parte"] for g in gastos if g["mi_parte"] is not None), Decimal("0"))
        if filtro == "Míos":
            gastos = [g for g in gastos if g["mi_parte"] is not None]
        return {
            "id_grupo": grupo["id_grupo"],
            "nombre_grupo": grupo["nombre_grupo"],
            "total_gastado": total,
            "gasto_por_persona": (total / len(integrantes)).quantize(CENTAVO),
            "saldo": pagado - asignado,
            "filtro": filtro,
            "gastos": [{
                "id_gasto": g["id_gasto"],
                "descripcion": g["descripcion"],
                "pagador": g["pagador"],
                "fecha": g["fecha"],
                "cantidad_participantes": g["cantidad_participantes"],
                "monto": g["monto"],
                "categoria": g["categoria_gasto"],
            } for g in gastos],
        }

    def formulario(self, id_usuario, id_grupo):
        grupo = self.grupo_del_usuario(id_usuario, id_grupo)
        return {
            "nombre_grupo": grupo["nombre_grupo"],
            "categorias": CATEGORIAS,
            "modos": MODOS,
            "integrantes": self.gasto_dao.get_integrantes(id_grupo),
        }

    def registrar(self, id_usuario, id_grupo, datos):
        self.grupo_del_usuario(id_usuario, id_grupo)
        descripcion = (datos.descripcion or "").strip()
        faltan = []
        if datos.monto is None:
            faltan.append("monto")
        if not descripcion:
            faltan.append("descripción")
        if not datos.categoria:
            faltan.append("categoría")
        if datos.id_pagador is None:
            faltan.append("quién pagó")
        if not datos.participantes:
            faltan.append("participantes")
        if faltan:
            raise ErrorCasoDeUso("4.a", "Datos obligatorios incompletos", faltan)
        if datos.monto <= 0:
            raise ErrorCasoDeUso("4.b", "El monto debe ser mayor a cero")
        if datos.categoria not in CATEGORIAS:
            raise ErrorCasoDeUso("categoria", "La categoría no es válida")
        if datos.modo not in MODOS:
            raise ErrorCasoDeUso("modo", "La división no es válida")

        integrantes = {i["id_usuario"] for i in self.gasto_dao.get_integrantes(id_grupo)}
        ids = [p.id_usuario for p in datos.participantes]
        if datos.id_pagador not in integrantes or any(i not in integrantes for i in ids):
            raise ErrorCasoDeUso("integrante", "Solo podés elegir integrantes del grupo")
        if len(set(ids)) != len(ids):
            raise ErrorCasoDeUso("integrante", "Hay participantes repetidos")

        if datos.modo == "Igual":
            montos = dividir_igual(datos.monto, len(ids))
        else:
            if any(p.monto_asignado is None for p in datos.participantes):
                raise ErrorCasoDeUso("4.a", "Datos obligatorios incompletos", ["monto de cada participante"])
            if any(p.monto_asignado < 0 for p in datos.participantes):
                raise ErrorCasoDeUso("monto_asignado", "Los montos asignados no pueden ser negativos")
            montos = [p.monto_asignado for p in datos.participantes]
            diferencia = datos.monto - sum(montos, Decimal("0"))
            if diferencia != 0:
                raise ErrorCasoDeUso("4.c", "La suma de los montos no coincide con el total", {"diferencia": float(diferencia)})

        self.gasto_dao.registrar(
            id_grupo, descripcion, datos.monto, datos.categoria, date.today(), datos.id_pagador, list(zip(ids, montos)),
        )
        return self.resumen(id_usuario, id_grupo)

    def grupo_del_usuario(self, id_usuario, id_grupo):
        grupo = self.gasto_dao.get_grupo(id_grupo, id_usuario)
        if grupo is None:
            raise ErrorCasoDeUso("grupo", "El viaje grupal no existe")
        return grupo