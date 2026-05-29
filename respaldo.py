import json
import os
import datetime
from conexion import obtener_conexion, cerrar_recursos
from ExceptionPersonalizada import ExceptionPersonalizada
from logger import registrar

BACKUP_DIR = "respaldos"


def _asegurar_directorio():
    os.makedirs(BACKUP_DIR, exist_ok=True)


def generar_respaldo():
    _asegurar_directorio()
    tablas = ["t_cliente", "t_producto", "t_venta"]
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor(dictionary=True)

        for tabla in tablas:
            cursor.execute(f"SELECT * FROM {tabla}")
            datos = cursor.fetchall()

            from decimal import Decimal
            datos_serializables = []
            for fila in datos:
                fila_limpia = {}
                for k, v in fila.items():
                    if isinstance(v, datetime.datetime):
                        fila_limpia[k] = str(v)
                    elif isinstance(v, Decimal):
                        fila_limpia[k] = float(v)
                    else:
                        fila_limpia[k] = v
                datos_serializables.append(fila_limpia)

            nombre_archivo = os.path.join(BACKUP_DIR, f"{tabla}_{timestamp}.json")
            with open(nombre_archivo, "w", encoding="utf-8") as f:
                json.dump(datos_serializables, f, ensure_ascii=False, indent=4)

            print(f"  ✔ Respaldo generado: {nombre_archivo} ({len(datos_serializables)} registros)")
            registrar("BACKUP", tabla, f"Archivo: {nombre_archivo}")

        print("\n✔ Respaldo completo generado correctamente.\n")
    except Exception as e:
        raise ExceptionPersonalizada(f"Error al generar respaldo: {e}")
    finally:
        cerrar_recursos(conexion, cursor)


def restaurar_respaldo():
    _asegurar_directorio()
    archivos = [f for f in os.listdir(BACKUP_DIR) if f.endswith(".json")]

    if not archivos:
        print("No existen archivos de respaldo en la carpeta 'respaldos/'.")
        return

    print("\nArchivos disponibles:")
    for i, archivo in enumerate(archivos, 1):
        print(f"  {i}. {archivo}")

    opcion = int(input("\nSelecciona el número del archivo a restaurar: ")) - 1
    if opcion < 0 or opcion >= len(archivos):
        print("Opción inválida.")
        return

    nombre_archivo = os.path.join(BACKUP_DIR, archivos[opcion])
    # Inferir tabla desde el nombre del archivo  (t_cliente_20240101_120000.json)
    tabla = archivos[opcion].rsplit("_", 2)[0]

    confirmar = input(f"¿Restaurar '{nombre_archivo}' en la tabla '{tabla}'? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Operación cancelada.")
        return

    with open(nombre_archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)

    if not datos:
        print("El archivo de respaldo está vacío.")
        return

    columnas = list(datos[0].keys())
    placeholders = ", ".join(["%s"] * len(columnas))
    cols_str     = ", ".join(columnas)
    sql = f"INSERT IGNORE INTO {tabla} ({cols_str}) VALUES ({placeholders})"

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute(f"TRUNCATE TABLE {tabla}")

        for fila in datos:
            valores = tuple(fila[c] for c in columnas)
            cursor.execute(sql, valores)

        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conexion.commit()
        print(f"✔ Tabla '{tabla}' restaurada con {len(datos)} registros.")
        registrar("RESTORE", tabla, f"Archivo: {nombre_archivo}")
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al restaurar respaldo: {e}")
    finally:
        cerrar_recursos(conexion, cursor)
