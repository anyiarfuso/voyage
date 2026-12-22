import logging
from datetime import date, datetime, timedelta

from app.persistencia.avisos_automaticos_dao import AvisosAutomaticosDao
from app.servicios_externos.api_clima import ApiClima
from app.servicios_externos.servicio_correo import ErrorCorreo, ServicioCorreo

DIAS_AVISO_VENCIMIENTO = 3
DIAS_AVISO_CLIMA = 2
DIAS_PRONOSTICO = 15
DIAS_EN_MENSAJE = 3
LLUVIA_PROBABLE = 60
NOMBRES_DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]

registro = logging.getLogger("voyage.tareas")


class ControladorAvisosAutomaticos:

    def __init__(self):
        self.dao = AvisosAutomaticosDao()
        self.api_clima = ApiClima()
        self.correo = ServicioCorreo()

    def ejecutar(self, ahora):
        hoy = ahora.date()
        resultado = {}
        resultado.update(self.dao.recordar_viajes(hoy + timedelta(days=1), ahora))
        resultado.update(self.avisar_clima(hoy, ahora))
        resultado.update(self.dao.promociones_por_vencer(hoy + timedelta(days=DIAS_AVISO_VENCIMIENTO), ahora))
        resultado.update(self.dao.resumen_semanal(ahora - timedelta(days=7), ahora))
        resultado.update(self.resumen_diario_admin(ahora))
        return resultado

    def avisar_clima(self, hoy, ahora):
        enviados = 0
        for viaje in self.dao.viajes_que_empiezan(hoy, hoy + timedelta(days=DIAS_AVISO_CLIMA)):
            hasta = min(viaje["fecha_fin"], hoy + timedelta(days=DIAS_PRONOSTICO), viaje["fecha_inicio"] + timedelta(days=DIAS_EN_MENSAJE - 1))
            try:
                dias = self.api_clima.pronostico(viaje["latitud_centro"], viaje["longitud_centro"], viaje["timezone"], viaje["fecha_inicio"], hasta)
            except Exception:
                registro.exception("No se pudo obtener el clima del itinerario %s", viaje["id_itinerario"])
                continue
            if not dias:
                continue
            ciudad = viaje["nombre_ciudad"]
            llueve = any((d["lluvia"] or 0) >= LLUVIA_PROBABLE for d in dias)
            titulo = f"Va a llover en {ciudad}" if llueve else f"Clima para tu viaje a {ciudad}"
            mensaje = " · ".join(self._describir(d) for d in dias) + ". Datos: Open-Meteo."
            enviados += self.dao.avisar_clima(viaje["id_itinerario"], titulo, mensaje, ahora)
        return {"avisos_de_clima": enviados}

    def _describir(self, dia):
        fecha = date.fromisoformat(dia["fecha"])
        texto = f"{NOMBRES_DIAS[fecha.weekday()]} {fecha.strftime('%d/%m')}: {round(dia['maxima'])}° / {round(dia['minima'])}°"
        if dia["lluvia"] is not None:
            texto += f", {dia['lluvia']}% de lluvia"
        return texto

    def resumen_diario_admin(self, ahora):
        inicio = datetime.combine(ahora.date(), datetime.min.time())
        destinatarios, mensaje = self.dao.resumen_diario_admin(inicio, ahora)
        for admin in destinatarios:
            try:
                self.correo.enviar_resumen_diario(admin["mail"], admin["nombre_completo"], mensaje)
            except ErrorCorreo:
                registro.exception("No se pudo enviar el resumen diario a %s", admin["mail"])
        return {"resumenes_diarios": len(destinatarios)}