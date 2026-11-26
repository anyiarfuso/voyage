import pymysql

from app import config


def obtener_conexion():
    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PUERTO,
        user=config.DB_USUARIO,
        password=config.DB_CONTRASENIA,
        database=config.DB_NOMBRE,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )