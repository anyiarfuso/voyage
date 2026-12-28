from datetime import datetime, timedelta

from app.persistencia.auditoria_dao import INICIO_CADENA, AuditoriaDao, calcular_huella

PERIODOS = {"hoy": 0, "7d": 7, "30d": 30, "todo": None}
CATEGORIAS = ["Accesos", "Solicitudes", "Mantenimiento", "Respaldos", "Descargas", "Cuenta", "Sesiones"]
POR_PAGINA = 25


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


def fecha_texto(fecha):
    return fecha.strftime("%d/%m/%Y %H:%M")


class ControladorAuditoria:

    def __init__(self):
        self.dao = AuditoriaDao()

    def verificar(self):
        anterior = INICIO_CADENA
        filas = self.dao.cadena()
        for fila in filas:
            esperada = calcular_huella(anterior, fila["id_usuario"], fila["fecha_hora"], fila["categoria"], fila["detalle"], fila["ip"])
            if esperada != fila["huella"]:
                return {"integro": False, "alterado_desde": fecha_texto(fila["fecha_hora"]), "cantidad": len(filas)}
            anterior = fila["huella"]
        return {"integro": True, "alterado_desde": None, "cantidad": len(filas)}

    def listar(self, periodo, categoria, id_admin, pagina):
        if periodo not in PERIODOS:
            raise ErrorCasoDeUso("periodo", "Elegí un período válido")
        if categoria and categoria not in CATEGORIAS:
            raise ErrorCasoDeUso("categoria", "Elegí una categoría válida")
        administradores = self.dao.administradores()
        if id_admin and id_admin not in [a["id_usuario"] for a in administradores]:
            raise ErrorCasoDeUso("administrador", "Elegí un administrador válido")
        dias = PERIODOS[periodo]
        hoy = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        desde = None if dias is None else hoy - timedelta(days=dias)
        filas, total = self.dao.listar(desde, categoria, id_admin, POR_PAGINA, (pagina - 1) * POR_PAGINA)
        return {
            "registros": [
                {"id_registro": f["id_registro"], "fecha": fecha_texto(f["fecha_hora"]), "administrador": f["nombre_completo"],
                 "categoria": f["categoria"], "detalle": f["detalle"], "ip": f["ip"]}
                for f in filas
            ],
            "total": total,
            "pagina": pagina,
            "paginas": max(1, -(-total // POR_PAGINA)),
            "por_pagina": POR_PAGINA,
            "categorias": CATEGORIAS,
            "administradores": [{"id_usuario": a["id_usuario"], "nombre": a["nombre_completo"]} for a in administradores],
            **self.verificar(),
        }