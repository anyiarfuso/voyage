import hashlib

NAVEGADORES = [("Edg/", "Edge"), ("OPR/", "Opera"), ("Firefox/", "Firefox"), ("Chrome/", "Chrome"),
               ("Safari/", "Safari"), ("Expo", "App Voyage"), ("okhttp", "App Voyage")]
SISTEMAS = [("Windows", "Windows"), ("Android", "Android"), ("iPhone", "iPhone"), ("iPad", "iPad"),
            ("Mac OS X", "Mac"), ("CrOS", "ChromeOS"), ("Linux", "Linux")]


def describir(user_agent):
    texto = (user_agent or "")[:400]
    navegador = next((nombre for clave, nombre in NAVEGADORES if clave in texto), "Navegador desconocido")
    sistema = next((nombre for clave, nombre in SISTEMAS if clave in texto), "sistema desconocido")
    return f"{navegador} en {sistema}"


def huella(descripcion):
    return hashlib.sha256(descripcion.encode("utf-8")).hexdigest()


def ocultar_ip(ip):
    if not ip or ip == "desconocida":
        return "desconocida"
    if ":" in ip:
        return ":".join(ip.split(":")[:3]) + ":…"
    partes = ip.split(".")
    return ".".join(partes[:3] + ["x"]) if len(partes) == 4 else ip


def hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()