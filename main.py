
from conexion import inicializar_pool
from ExceptionPersonalizada import ExceptionPersonalizada
from logger import ver_historial, registrar
from respaldo import generar_respaldo, restaurar_respaldo

import crud_cliente  as cli
import crud_producto as prod
import crud_venta    as venta


def _linea(char="─", ancho=55):
    print(char * ancho)

def _titulo(texto):
    _linea()
    print(f"  {texto}")
    _linea()


def menu_clientes():
    opciones = {
        "1": ("Insertar cliente",    cli.insertar_cliente),
        "2": ("Listar clientes",     cli.listar_clientes),
        "3": ("Actualizar cliente",  cli.actualizar_cliente),
        "4": ("Eliminar cliente",    cli.eliminar_cliente),
        "5": ("Truncar tabla",       cli.truncar_clientes),
    }
    _submenu("CLIENTES", opciones)


def menu_productos():
    opciones = {
        "1": ("Insertar producto",   prod.insertar_producto),
        "2": ("Listar productos",    prod.listar_productos),
        "3": ("Actualizar producto", prod.actualizar_producto),
        "4": ("Eliminar producto",   prod.eliminar_producto),
        "5": ("Truncar tabla",       prod.truncar_productos),
    }
    _submenu("PRODUCTOS", opciones)


def menu_ventas():
    opciones = {
        "1": ("Registrar venta",    venta.insertar_venta),
        "2": ("Listar ventas",      venta.listar_ventas),
        "3": ("Eliminar venta",     venta.eliminar_venta),
        "4": ("Truncar tabla",      venta.truncar_ventas),
    }
    _submenu("VENTAS", opciones)


def _submenu(nombre, opciones):
    while True:
        _titulo(f"GESTIÓN DE {nombre}")
        for key, (label, _) in opciones.items():
            print(f"  {key}. {label}")
        print("  0. Volver al menú principal")
        _linea()
        opcion = input("  Elige una opción: ").strip()

        if opcion == "0":
            break
        elif opcion in opciones:
            try:
                opciones[opcion][1]()
            except ExceptionPersonalizada as e:
                print(f"\n⚠  {e}\n")
            except ValueError:
                print("\n⚠  Dato inválido. Verifica el tipo de valor ingresado.\n")
        else:
            print("  Opción no válida. Intenta de nuevo.")


def menu_principal():
    while True:
        _titulo("MENÚ PRINCIPAL — SISTEMA TIENDA")
        print("  1. Gestión de Clientes")
        print("  2. Gestión de Productos")
        print("  3. Gestión de Ventas")
        print("  ─────────────────────────")
        print("  4. Ver historial de cambios (.log)")
        print("  5. Generar respaldo (.json)")
        print("  6. Restaurar desde respaldo (.json)")
        print("  ─────────────────────────")
        print("  0. Salir")
        _linea()
        opcion = input("  Elige una opción: ").strip()

        try:
            if   opcion == "1": menu_clientes()
            elif opcion == "2": menu_productos()
            elif opcion == "3": menu_ventas()
            elif opcion == "4": ver_historial()
            elif opcion == "5": generar_respaldo()
            elif opcion == "6": restaurar_respaldo()
            elif opcion == "0":
                print("\n  Hasta luego!\n")
                break
            else:
                print("  Opción no válida. Intenta de nuevo.")
        except ExceptionPersonalizada as e:
            print(f"\n⚠  {e}\n")
        except Exception as e:
            print(f"\n⚠  Error inesperado: {e}\n")



if __name__ == "__main__":
    try:
        inicializar_pool()
        menu_principal()
    except ExceptionPersonalizada as e:
        print(f"\n[FATAL] {e}")
    except KeyboardInterrupt:
        print("\n\n  Programa interrumpido por el usuario.")
