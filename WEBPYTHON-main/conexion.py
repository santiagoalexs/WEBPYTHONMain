import mysql.connector
from mysql.connector import Error

def obtener_conexion():
    try:
        conexion = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',  # Cambia si tu MySQL tiene contraseña
            database='universidad'
        )
        if conexion.is_connected():
            print("✅ Conexión exitosa a la base de datos")
            return conexion
    except Error as e:
        print("❌ Error al conectar con la base de datos:", e)
        return None
