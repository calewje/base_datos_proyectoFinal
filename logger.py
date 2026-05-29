import os
import datetime

LOG_FILE = "historial_cambios.log"

def registrar(accion: str, tabla: str, detalle: str):
    """Escribe una entrada en el archivo de historial .log"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"[{timestamp}] ACCION: {accion} | TABLA: {tabla} | DETALLE: {detalle}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(linea)

def ver_historial():
    """Muestra el contenido del archivo .log en consola"""
    if not os.path.exists(LOG_FILE):
        print("No existe historial de cambios aún.")
        return
    print("\n" + "=" * 70)
    print("           HISTORIAL DE CAMBIOS")
    print("=" * 70)
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        contenido = f.read()
        if contenido.strip() == "":
            print("El historial está vacío.")
        else:
            print(contenido)
    print("=" * 70)
