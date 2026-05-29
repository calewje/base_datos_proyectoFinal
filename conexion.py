import mysql.connector
from mysql.connector import pooling
from ExceptionPersonalizada import ExceptionPersonalizada

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "tienda_db",
    "raise_on_warnings": True,
}

POOL_NAME = "tienda_pool"
POOL_SIZE = 5  
_pool = None


def inicializar_pool():
    """Crea el pool de conexiones. Llama esto al arrancar la aplicación."""
    global _pool
    try:
        _pool = mysql.connector.pooling.MySQLConnectionPool(
            pool_name=POOL_NAME,
            pool_size=POOL_SIZE,
            pool_reset_session=True,
            **DB_CONFIG,
        )
        print(f"[POOL] Pool '{POOL_NAME}' creado con {POOL_SIZE} conexiones.")
    except mysql.connector.Error as e:
        raise ExceptionPersonalizada(f"No se pudo inicializar el pool: {e}")


def obtener_conexion():
    """Obtiene una conexión del pool. Recuerda llamar .close() al terminar."""
    global _pool
    if _pool is None:
        inicializar_pool()
    try:
        return _pool.get_connection()
    except mysql.connector.Error as e:
        raise ExceptionPersonalizada(f"Error al obtener conexión del pool: {e}")


def cerrar_recursos(conexion, cursor):
    """Cierra cursor y devuelve la conexión al pool de forma segura."""
    try:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()   # devuelve al pool, no destruye la conexión
    except Exception:
        pass
