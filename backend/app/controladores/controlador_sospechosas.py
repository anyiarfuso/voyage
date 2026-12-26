import os
from collections import defaultdict, deque
from datetime import datetime, timedelta

from app import config
from app.dispositivos import ocultar_ip
from app.persistencia.sospechosas_dao import SospechosasDao

VENTANAS = {"24h": (timedelta(hours=24), "las últimas 24 horas"), "7d": (timedelta(days=7), "los últimos 7 días")}
MIN_CUENTAS_MISMA_IP = 4
MIN_COMERCIOS_EN_UNA_HORA = 3
MIN_CANJES_MISMA_PROMO = 5
MIN_CUENTAS_PROBADAS = 5
MIN_FALLOS_POR_CUENTA = 10
MIN_REPORTES = 5
MAXIMO_EVIDENCIA = 8
LINEAS_LOG = 20000
FALLOS_CONTADOS = ("FALLIDO 1.a", "FALLIDO 1.d")
IPS_LOCALES = ("127.", "::1", "testclient", "desconocida", "localhost")


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje


def es_local(ip):
    return not ip or ip.startswith(IPS_LOCALES)


def fecha_corta(fecha):
    return fecha.strftime("%d/%m %H:%M")


def alerta(clave, titulo, gravedad, detalle, consejo, cuando, evidencia):
    return {
        "clave": clave,
        "titulo": titulo,
        "gravedad": gravedad,
        "detalle": detalle,
        "consejo": consejo,
        "cuando": fecha_corta(cuando),
        "orden": cuando,
        "evidencia": evidencia[:MAXIMO_EVIDENCIA],
        "mas": max(0, len(evidencia) - MAXIMO_EVIDENCIA),
    }


def leer_accesos(desde):
    archivo = config.ARCHIVO_LOG_ACCESOS
    if not archivo or not os.path.isfile(archivo):
        return []
    with open(archivo, encoding="utf-8", errors="replace") as entrada:
        lineas = deque(entrada, maxlen=LINEAS_LOG)
    accesos = []
    for linea in lineas:
        partes = linea.rstrip("\n").split(" | ")
        if len(partes) != 4:
            continue
        try:
            fecha = datetime.strptime(partes[0], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
        if fecha >= desde:
            accesos.append({"fecha": fecha, "resultado": partes[1], "mail": partes[2].strip().lower(), "ip": partes[3].strip()})
    return accesos


class ControladorSospechosas:

    def __init__(self):
        self.dao = SospechosasDao()

    def revisar(self, periodo="24h", ahora=None):
        if periodo not in VENTANAS:
            raise ErrorCasoDeUso("periodo", "El período tiene que ser 24h o 7d")
        ahora = ahora or datetime.now()
        duracion, texto = VENTANAS[periodo]
        desde = ahora - duracion
        alertas = (self.misma_conexion(desde, texto) + self.canjes_raros(desde, texto)
                   + self.intentos_fallidos(desde, texto) + self.reportes_masivos(desde, texto))
        alertas.sort(key=lambda a: (a["gravedad"] != "Alta", -a["orden"].timestamp()))
        for a in alertas:
            del a["orden"]
        return {
            "periodo": periodo,
            "ventana": texto,
            "revisado": ahora.strftime("%d/%m/%Y %H:%M"),
            "resumen": {"total": len(alertas), "altas": sum(1 for a in alertas if a["gravedad"] == "Alta"),
                        "medias": sum(1 for a in alertas if a["gravedad"] == "Media")},
            "alertas": alertas,
        }

    def misma_conexion(self, desde, texto):
        por_ip = defaultdict(dict)
        for fila in self.dao.primeros_accesos(desde):
            if not es_local(fila["ip"]):
                actual = por_ip[fila["ip"]].get(fila["id_usuario"])
                if actual is None or fila["primera_vez"] < actual["primera_vez"]:
                    por_ip[fila["ip"]][fila["id_usuario"]] = fila
        alertas = []
        for ip, cuentas in por_ip.items():
            if len(cuentas) < MIN_CUENTAS_MISMA_IP:
                continue
            filas = sorted(cuentas.values(), key=lambda f: f["primera_vez"])
            alertas.append(alerta(
                f"conexion:{ocultar_ip(ip)}", "Varias cuentas nuevas desde la misma conexión",
                "Alta" if len(filas) >= MIN_CUENTAS_MISMA_IP * 2 else "Media",
                f"{len(filas)} cuentas entraron por primera vez desde la conexión {ocultar_ip(ip)} en {texto}.",
                "Puede ser una red compartida, como una facultad o un hotel. Si los nombres o los mails se parecen, "
                "pueden ser cuentas armadas para aprovechar promociones.",
                filas[-1]["primera_vez"], [f"{fecha_corta(f['primera_vez'])} · {f['mail']}" for f in filas],
            ))
        return alertas

    def canjes_raros(self, desde, texto):
        por_usuario = defaultdict(list)
        for k in self.dao.canjes(desde):
            por_usuario[k["id_usuario"]].append(k)
        alertas = []
        for id_usuario, canjes in por_usuario.items():
            persona = f"{canjes[0]['nombre_completo']} ({canjes[0]['mail']})"
            inicio = 0
            mejor = []
            for fin, k in enumerate(canjes):
                while k["fecha"] - canjes[inicio]["fecha"] > timedelta(hours=1):
                    inicio += 1
                tramo = canjes[inicio:fin + 1]
                if len({c["cuit"] for c in tramo}) > len({c["cuit"] for c in mejor}):
                    mejor = tramo
            comercios = len({c["cuit"] for c in mejor})
            if comercios >= MIN_COMERCIOS_EN_UNA_HORA:
                alertas.append(alerta(
                    f"comercios:{id_usuario}", "Canjes en varios comercios en menos de una hora", "Alta",
                    f"{persona} canjeó en {comercios} comercios distintos en menos de una hora.",
                    "Es difícil estar en tantos lugares tan rápido: puede estar compartiendo sus códigos o usando la cuenta de otra persona.",
                    mejor[-1]["fecha"], [f"{fecha_corta(c['fecha'])} · {c['razon_social']} · {c['titulo_promo']}" for c in mejor],
                ))
            por_promo = defaultdict(list)
            for k in canjes:
                por_promo[(k["cuit"], k["id_promocion"])].append(k)
            for (cuit, promo), lista in por_promo.items():
                if len(lista) >= MIN_CANJES_MISMA_PROMO:
                    alertas.append(alerta(
                        f"promo:{id_usuario}:{cuit}:{promo}", "Muchos canjes de la misma promoción", "Media",
                        f"{persona} canjeó {len(lista)} veces “{lista[0]['titulo_promo']}” de {lista[0]['razon_social']} en {texto}.",
                        "Revisá con el comercio si la promoción admite varios usos por persona.",
                        lista[-1]["fecha"], [fecha_corta(c["fecha"]) for c in lista],
                    ))
        return alertas

    def intentos_fallidos(self, desde, texto):
        fallos = [a for a in leer_accesos(desde) if a["resultado"] in FALLOS_CONTADOS]
        por_ip = defaultdict(list)
        por_mail = defaultdict(list)
        for f in fallos:
            por_ip[f["ip"]].append(f)
            por_mail[f["mail"]].append(f)
        alertas = []
        for ip, lista in por_ip.items():
            cuentas = sorted({f["mail"] for f in lista})
            if len(cuentas) >= MIN_CUENTAS_PROBADAS:
                alertas.append(alerta(
                    f"probadas:{ocultar_ip(ip)}", "Alguien probó contraseñas en varias cuentas", "Alta",
                    f"Desde la conexión {ocultar_ip(ip)} hubo {len(lista)} intentos fallidos sobre {len(cuentas)} cuentas distintas en {texto}.",
                    "Es el patrón típico de alguien que prueba contraseñas filtradas. El límite de pedidos lo frena, pero conviene avisar "
                    "a esas cuentas que cambien su contraseña.",
                    lista[-1]["fecha"], cuentas,
                ))
        for mail, lista in por_mail.items():
            if len(lista) >= MIN_FALLOS_POR_CUENTA:
                ips = sorted({ocultar_ip(f["ip"]) for f in lista})
                alertas.append(alerta(
                    f"fallos:{mail}", "Muchos intentos fallidos en una cuenta", "Media",
                    f"La cuenta {mail} tuvo {len(lista)} intentos fallidos de inicio de sesión en {texto}, desde {len(ips)} "
                    f"{'conexión' if len(ips) == 1 else 'conexiones distintas'}.",
                    "Puede ser alguien que se olvidó la contraseña o alguien intentando entrar a la cuenta.",
                    lista[-1]["fecha"], [f"Conexión {ip}" for ip in ips],
                ))
        return alertas

    def reportes_masivos(self, desde, texto):
        por_usuario = defaultdict(list)
        for r in self.dao.reportes(desde):
            por_usuario[r["id_usuario"]].append(r)
        alertas = []
        for id_usuario, lista in por_usuario.items():
            if len(lista) >= MIN_REPORTES:
                alertas.append(alerta(
                    f"reportes:{id_usuario}", "Un viajero reportó muchas promociones", "Media",
                    f"{lista[0]['nombre_completo']} ({lista[0]['mail']}) hizo {len(lista)} reportes en {texto}.",
                    "Puede ser alguien atento o alguien intentando que bajen promociones de la competencia.",
                    lista[-1]["fecha"], [f"{fecha_corta(r['fecha'])} · {r['titulo_promo']}" for r in lista],
                ))
        return alertas

    def avisar(self, ahora):
        importantes = [a for a in self.revisar("24h", ahora)["alertas"] if a["gravedad"] == "Alta"]
        if not importantes:
            return {"avisos_sospechosos": 0}
        detalle = "; ".join(a["titulo"].lower() for a in importantes[:3])
        inicio = datetime.combine(ahora.date(), datetime.min.time())
        enviados = self.dao.avisar_admins("Actividad sospechosa",
                                          f"{len(importantes)} alerta(s) importante(s): {detalle}.", ahora, inicio)
        return {"avisos_sospechosos": enviados}