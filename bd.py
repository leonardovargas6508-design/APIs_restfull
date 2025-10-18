
import pymysql

def obtener_conexion():
    # Ajusta estos valores a tu entorno local de MySQL
    return pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="juegos",
        charset="utf8mb4",
        autocommit=False
    )
