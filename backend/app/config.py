import os

from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PUERTO = int(os.getenv("DB_PUERTO", "3306"))
DB_USUARIO = os.getenv("DB_USUARIO", "root")
DB_CONTRASENIA = os.getenv("DB_CONTRASENIA", "")
DB_NOMBRE = os.getenv("DB_NOMBRE", "voyage")
OPENTRIPMAP_KEY = os.getenv("OPENTRIPMAP_KEY", "")
VOYAGE_CONTACTO = os.getenv("VOYAGE_CONTACTO", "sin contacto")
GEOAPIFY_KEY = os.getenv("GEOAPIFY_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
SESION_CLAVE = os.getenv("SESION_CLAVE", "")
if len(SESION_CLAVE) < 32:
    raise RuntimeError("Falta SESION_CLAVE en el .env o tiene menos de 32 caracteres")
SESION_HORAS = int(os.getenv("SESION_HORAS", "24"))
CONTACTO_SOPORTE = os.getenv("CONTACTO_SOPORTE", "soporte@vyntextravel.com")
SMTP_SERVIDOR = os.getenv("SMTP_SERVIDOR", "smtp.gmail.com")
SMTP_PUERTO = int(os.getenv("SMTP_PUERTO", "587"))
SMTP_USUARIO = os.getenv("SMTP_USUARIO", "")
SMTP_CONTRASENIA = os.getenv("SMTP_CONTRASENIA", "")
MAIL_REMITENTE = os.getenv("MAIL_REMITENTE", "") or SMTP_USUARIO
APP_URL = os.getenv("APP_URL", "http://localhost:8081")
CARPETA_FOTOS = os.getenv("CARPETA_FOTOS", "fotos")
CARPETA_ADJUNTOS = os.getenv("CARPETA_ADJUNTOS", "adjuntos")
ARCHIVO_LOG_ACCESOS = os.getenv("ARCHIVO_LOG_ACCESOS", "accesos.log")
PAGO_SIMULADO = os.getenv("PAGO_SIMULADO", "Aprobado")
REINTEGRO_SIMULADO = os.getenv("REINTEGRO_SIMULADO", "Reintegrado")
LIMITE_PEDIDOS = os.getenv("LIMITE_PEDIDOS", "1") != "0"
CARPETA_RESPALDOS = os.getenv("CARPETA_RESPALDOS", "respaldos")