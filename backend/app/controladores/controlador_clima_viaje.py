import logging
from datetime import date, timedelta

from app.controladores.controlador_modificar_itinerario import ControladorModificarItinerario, ErrorCasoDeUso
from app.persistencia.clima_dao import ClimaDao
from app.servicios_externos.api_clima import ApiClima

DIAS_PRONOSTICO = 15
LLUVIA_PROBABLE = 60
CALOR = 32
FRIO = 5
NOMBRES_DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
ESTADOS = [
    ((0,), "soleado", "Despejado"),
    ((1, 2), "parcial", "Parcialmente nublado"),
    ((3,), "nublado", "Nublado"),
    ((45, 48), "niebla", "Niebla"),
    ((51, 53, 55, 56, 57), "llovizna", "Llovizna"),
    ((61, 63, 65, 66, 67, 80, 81, 82), "lluvia", "Lluvia"),
    ((71, 73, 75, 77, 85, 86), "nieve", "Nieve"),
    ((95, 96, 99), "tormenta", "Tormenta"),
]

registro = logging.getLogger("voyage.clima")


def estado_del_cielo(codigo):
    for codigos, estado, descripcion in ESTADOS:
        if codigo in codigos:
            return estado, descripcion
    return "nublado", "Nublado"


class ControladorClimaViaje(ControladorModificarItinerario):

    def __init__(self):
        super().__init__()
        self.clima_dao = ClimaDao()
        self.api_clima = ApiClima()

    def consejos(self, dias):
        consejos = []
        lluviosos = [d for d in dias if (d["lluvia"] or 0) >= LLUVIA_PROBABLE]
        if lluviosos:
            consejos.append("Llevá paraguas el " + " y el ".join(NOMBRES_DIAS[date.fromisoformat(d["fecha"]).weekday()] for d in lluviosos[:2]))
        if any(d["maxima"] >= CALOR for d in dias):
            consejos.append("Va a hacer calor: llevá agua y protector solar")
        if any(d["minima"] <= FRIO for d in dias):
            consejos.append("Va a hacer frío: llevá abrigo")
        return consejos

    def clima(self, id_usuario, id_itinerario):
        itinerario = self.itinerario_visible(id_usuario, id_itinerario)
        ciudad = self.clima_dao.get_ciudad(id_itinerario)
        hoy = date.today()
        respuesta = {
            "ciudad": itinerario["nombre_ciudad"],
            "nombre_grupo": itinerario["nombre_grupo"],
            "fecha_inicio": itinerario["fecha_inicio"],
            "fecha_fin": itinerario["fecha_fin"],
            "dias": [],
            "consejos": [],
            "aviso": None,
        }
        desde = max(itinerario["fecha_inicio"], hoy)
        hasta = min(itinerario["fecha_fin"], hoy + timedelta(days=DIAS_PRONOSTICO))
        if itinerario["fecha_fin"] < hoy:
            respuesta["aviso"] = "El viaje ya terminó, no hay pronóstico para mostrar."
            return respuesta
        if desde > hasta:
            disponible = itinerario["fecha_inicio"] - timedelta(days=DIAS_PRONOSTICO)
            respuesta["aviso"] = f"El pronóstico va a estar disponible desde el {disponible.strftime('%d/%m')}, 15 días antes del viaje."
            return respuesta
        try:
            dias = self.api_clima.pronostico(ciudad["latitud_centro"], ciudad["longitud_centro"], ciudad["timezone"], desde, hasta)
        except Exception:
            registro.exception("No se pudo obtener el clima del itinerario %s", id_itinerario)
            raise ErrorCasoDeUso("clima", "No se pudo obtener el clima. Probá de nuevo en un rato.")
        dias = [d for d in dias if d["maxima"] is not None and d["minima"] is not None]
        for d in dias:
            estado, descripcion = estado_del_cielo(d.get("codigo"))
            fecha = date.fromisoformat(d["fecha"])
            respuesta["dias"].append({
                "fecha": d["fecha"],
                "dia": (fecha - itinerario["fecha_inicio"]).days + 1,
                "estado": estado,
                "descripcion": descripcion,
                "maxima": round(d["maxima"]),
                "minima": round(d["minima"]),
                "lluvia": d["lluvia"],
                "horas": [
                    {
                        "hora": h["hora"],
                        "temperatura": round(h["temperatura"]),
                        "lluvia": h["lluvia"],
                        "estado": estado_del_cielo(h["codigo"])[0],
                    }
                    for h in d.get("horas", []) if h["temperatura"] is not None
                ],
            })
        respuesta["consejos"] = self.consejos(dias)
        if hasta < itinerario["fecha_fin"]:
            respuesta["aviso"] = "Los días siguientes van a aparecer a medida que se acerquen."
        return respuesta