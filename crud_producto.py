from conexion import obtener_conexion, cerrar_recursos
from ExceptionPersonalizada import ExceptionPersonalizada
from logger import registrar

def _validar_producto(nombre, precio, unidades):
    if not nombre.strip():
        raise ExceptionPersonalizada("El nombre del producto no puede ir vacío.")
    if precio <= 0:
        raise ExceptionPersonalizada("El precio debe ser mayor a 0.")
    if unidades < 0:
        raise ExceptionPersonalizada("Las unidades no pueden ser negativas.")

def insertar_producto():
    nombre   = input("Nombre del producto: ").strip()
    precio   = float(input("Precio             : "))
    unidades = int(input("Unidades           : "))

    _validar_producto(nombre, precio, unidades)

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        sql = "INSERT INTO t_producto (producto, precio, unidades) VALUES (%s, %s, %s)"
        cursor.execute(sql, (nombre, precio, unidades))
        conexion.commit()
        print("✔ Producto insertado correctamente.")
        registrar("INSERT", "t_producto", f"nombre={nombre}, precio={precio}, unidades={unidades}")
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al insertar producto: {e}")
    finally:
        cerrar_recursos(conexion, cursor)



def listar_productos():
    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute("SELECT * FROM t_producto")
        datos = cursor.fetchall()
        print("\n" + "-" * 60)
        print(f"{'ID':<5} {'PRODUCTO':<25} {'PRECIO':>10} {'UNIDADES':>8}")
        print("-" * 60)
        for fila in datos:
            print(f"{fila[0]:<5} {fila[1]:<25} ${fila[2]:>9.2f} {fila[3]:>8}")
        print("-" * 60)
        print(f"Total registros: {len(datos)}\n")
    except Exception as e:
        raise ExceptionPersonalizada(f"Error al listar productos: {e}")
    finally:
        cerrar_recursos(conexion, cursor)


def actualizar_producto():
    id_producto = int(input("ID del producto a modificar: "))

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute(
            "SELECT producto, precio, unidades FROM t_producto WHERE id_producto = %s",
            (id_producto,),
        )
        fila = cursor.fetchone()

        if fila is None:
            print("No existe un producto con ese ID.")
            return

        nombre_act, precio_act, unidades_act = fila
        print("(Deja en blanco para mantener el valor actual)")

        nombre_inp   = input(f"Nombre   [{nombre_act}]  : ").strip()
        precio_inp   = input(f"Precio   [{precio_act}]  : ").strip()
        unidades_inp = input(f"Unidades [{unidades_act}]: ").strip()

        nombre   = nombre_inp   if nombre_inp   else nombre_act
        precio   = float(precio_inp)   if precio_inp   else float(precio_act)
        unidades = int(unidades_inp)   if unidades_inp else int(unidades_act)

        _validar_producto(nombre, precio, unidades)

        sql = "UPDATE t_producto SET producto=%s, precio=%s, unidades=%s WHERE id_producto=%s"
        cursor.execute(sql, (nombre, precio, unidades, id_producto))
        conexion.commit()
        print("✔ Producto actualizado correctamente.")
        registrar("UPDATE", "t_producto", f"id={id_producto}, nombre={nombre}, precio={precio}")
    except ExceptionPersonalizada:
        raise
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al actualizar producto: {e}")
    finally:
        cerrar_recursos(conexion, cursor)

def eliminar_producto():
    id_producto = int(input("ID del producto a eliminar: "))
    confirmar   = input(f"¿Seguro que deseas eliminar el producto #{id_producto}? (s/n): ").strip().lower()

    if confirmar != "s":
        print("Operación cancelada.")
        return

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute("DELETE FROM t_producto WHERE id_producto = %s", (id_producto,))
        conexion.commit()
        print("✔ Producto eliminado correctamente.")
        registrar("DELETE", "t_producto", f"id={id_producto}")
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al eliminar producto: {e}")
    finally:
        cerrar_recursos(conexion, cursor)

def truncar_productos():
    confirmar = input("¿Seguro que deseas TRUNCAR la tabla t_producto? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Operación cancelada.")
        return

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE t_producto")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conexion.commit()
        print("✔ Tabla t_producto truncada.")
        registrar("TRUNCATE", "t_producto", "Tabla vaciada por el usuario")
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al truncar productos: {e}")
    finally:
        cerrar_recursos(conexion, cursor)
