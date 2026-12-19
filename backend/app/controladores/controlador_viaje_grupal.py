import secrets
from datetime import date

from app import config
from app.persistencia.grupo_dao import GrupoDao

ALFABETO_CODIGO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
LARGO_CODIGO = 8
INTENTOS_CODIGO = 5


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorViajeGrupal:

    def __init__(self):
        self.grupo_dao = GrupoDao()

    def puede_crear(self, id_usuario):
        return {"premium": self.grupo_dao.tiene_premium(id_usuario)}

    def crear_viaje_grupal(self, id_usuario, datos):
        if not self.grupo_dao.tiene_premium(id_usuario):
            raise ErrorCasoDeUso("premium", "Los viajes grupales son una función Premium (RN4)")

        datos = {
            **datos,
            "nombre_grupo": " ".join((datos["nombre_grupo"] or "").split()),
            "descripcion": " ".join((datos["descripcion"] or "").split()) or None,
        }
        faltantes = []
        if not datos["nombre_grupo"]:
            faltantes.append("Nombre del viaje")
        ciudad = self.grupo_dao.get_ciudad(datos["id_ciudad"]) if datos["id_ciudad"] else None
        if ciudad is None:
            faltantes.append("Destino")
        if datos["fecha_inicio"] is None:
            faltantes.append("Fecha de inicio")
        if datos["fecha_fin"] is None:
            faltantes.append("Fecha de fin")
        if datos["presupuesto_medio"] is None:
            faltantes.append("Presupuesto por persona")
        if faltantes:
            raise ErrorCasoDeUso("2.a", "Datos obligatorios incompletos", faltantes)

        if datos["fecha_inicio"] < date.today() or datos["fecha_fin"] < datos["fecha_inicio"]:
            raise ErrorCasoDeUso("2.b", "Fechas inválidas")

        for _ in range(INTENTOS_CODIGO):
            codigo = self.generar_codigo()
            id_grupo = self.grupo_dao.crear(id_usuario, datos, codigo)
            if id_grupo is not None:
                break
        else:
            raise ErrorCasoDeUso("codigo", "No pudimos generar el código de invitación. Probá de nuevo")

        return self.invitacion(self.grupo_dao.get_grupo(id_grupo, id_usuario))

    def ver_grupo(self, id_grupo, id_usuario):
        grupo = self.grupo_dao.get_grupo(id_grupo, id_usuario)
        if grupo is None:
            raise ErrorCasoDeUso("grupo", "El viaje grupal no existe")
        return self.invitacion(grupo)

    def generar_codigo(self):
        return "VYG-" + "".join(secrets.choice(ALFABETO_CODIGO) for _ in range(LARGO_CODIGO))

    def invitacion(self, grupo):
        codigo = grupo["codigo_invitacion"]
        enlace = f"{config.APP_URL}/?unirse={codigo}"
        return {
            **grupo,
            "vigente_hasta": grupo["fecha_fin"],
            "enlace_invitacion": enlace,
            "mensaje_invitacion": f"¡Sumate a «{grupo['nombre_grupo']}» en Voyage! Usá el código {codigo} o entrá a {enlace}",
        }