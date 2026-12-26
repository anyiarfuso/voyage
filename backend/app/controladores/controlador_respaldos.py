import os
import re
from datetime import datetime, timedelta
from pathlib import Path

from app import config
from app.persistencia.respaldo_dao import RespaldoDao
from app.persistencia.servicios_dao import ServiciosDao

PATRON = re.compile(r"^voyage-(\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})\.sql$")
FORMATO = "%Y-%m-%d_%H-%M-%S"
CONSERVAR = 7
ESPERA_MINIMA = timedelta(minutes=1)
HORAS_AL_DIA = 26


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


def tamanio(bytes_):
    if bytes_ < 1024 * 1024:
        return f"{max(1, round(bytes_ / 1024))} KB"
    return f"{bytes_ / (1024 * 1024):.1f} MB".replace(".", ",")


def hace(fecha, ahora):
    minutos = max(0, int((ahora - fecha).total_seconds() // 60))
    if minutos < 1:
        return "recién"
    if minutos < 60:
        return f"hace {minutos} min"
    horas = minutos // 60
    if horas < 24:
        return f"hace {horas} h"
    dias = horas // 24
    return f"hace {dias} {'día' if dias == 1 else 'días'}"


class ControladorRespaldos:

    def __init__(self):
        self.dao = RespaldoDao()
        self.servicios_dao = ServiciosDao()

    def carpeta(self):
        return Path(config.CARPETA_RESPALDOS)

    def archivos(self):
        carpeta = self.carpeta()
        if not carpeta.is_dir():
            return []
        encontrados = []
        for archivo in carpeta.iterdir():
            m = PATRON.match(archivo.name)
            if m and archivo.is_file():
                encontrados.append((datetime.strptime(m.group(1), FORMATO), archivo))
        return sorted(encontrados, reverse=True)

    def listar(self, ahora=None):
        ahora = ahora or datetime.now()
        respaldos = [
            {"archivo": archivo.name, "fecha": fecha.strftime("%d/%m/%Y %H:%M"), "hace": hace(fecha, ahora),
             "tamanio": tamanio(archivo.stat().st_size)}
            for fecha, archivo in self.archivos()
        ]
        ultimo = self.archivos()[0][0] if respaldos else None
        return {
            "ultimo": respaldos[0] if respaldos else None,
            "al_dia": bool(ultimo and ahora - ultimo <= timedelta(hours=HORAS_AL_DIA)),
            "respaldos": respaldos,
            "conservados": CONSERVAR,
            "carpeta": f"backend/{self.carpeta().name}",
        }

    def crear(self, ahora=None, manual=False):
        ahora = ahora or datetime.now()
        existentes = self.archivos()
        if manual and existentes and ahora - existentes[0][0] < ESPERA_MINIMA:
            raise ErrorCasoDeUso("espera", "Ya se hizo un respaldo hace menos de un minuto.")
        carpeta = self.carpeta()
        carpeta.mkdir(parents=True, exist_ok=True)
        final = carpeta / f"voyage-{ahora.strftime(FORMATO)}.sql"
        parcial = carpeta / (final.name + ".parcial")
        try:
            with open(parcial, "w", encoding="utf-8", newline="\n") as salida:
                salida.write(f"-- Respaldo de la base de Voyage\n-- Generado el {ahora.strftime('%d/%m/%Y %H:%M')}\n"
                             "-- Para restaurar: crear una base vacía, seleccionarla y ejecutar este archivo completo.\n"
                             "SET NAMES utf8mb4;\nSET FOREIGN_KEY_CHECKS = 0;\n")
                tablas, filas = self.dao.volcar(salida.write)
                salida.write("\nSET FOREIGN_KEY_CHECKS = 1;\n")
            os.replace(parcial, final)
        finally:
            if parcial.exists():
                parcial.unlink()
        self.limpiar()
        return {**self.listar(ahora), "tablas": tablas, "filas": filas}

    def limpiar(self):
        for _, archivo in self.archivos()[CONSERVAR:]:
            archivo.unlink()

    def automatico(self, ahora):
        if any(fecha.date() == ahora.date() for fecha, _ in self.archivos()):
            return {"respaldos_hechos": 0}
        try:
            self.crear(ahora)
            return {"respaldos_hechos": 1}
        except Exception as e:
            self.servicios_dao.avisar_admins("Respaldo", "Falló el respaldo de la base",
                                             f"No se pudo guardar el respaldo diario ({type(e).__name__}). "
                                             "Revisá que la base esté funcionando y que haya espacio en el disco.", ahora)
            return {"respaldos_hechos": 0, "respaldos_fallidos": 1}