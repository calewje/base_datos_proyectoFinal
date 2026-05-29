from conexion import obtener_conexion, cerrar_recursos
from ExceptionPersonalizada import ExceptionPersonalizada
from logger import registrar

def _existe_id(cursor, tabla, campo, valor):
    cursor.execute(f"SELECT 1 FROM {tabla} WHERE {campo} = %s", (valor,))
    return cursor.fetchone() is not None


def insertar_venta():
    id_cliente  = int(input("ID del cliente  : "))
    id_producto = int(input("ID del producto : "))
    cantidad    = int(input("Cantidad        : "))

    if cantidad <= 0:
        raise ExceptionPersonalizada("La cantidad debe ser mayor a 0.")

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()

        if not _existe_id(cursor, "t_cliente", "id_cliente", id_cliente):
            raise ExceptionPersonalizada(f"No existe un cliente con ID {id_cliente}.")

        cursor.execute(
            "SELECT precio, unidades FROM t_producto WHERE id_producto = %s",
            (id_producto,),
        )
        prod = cursor.fetchone()
        if prod is None:
            raise ExceptionPersonalizada(f"No existe un producto con ID {id_producto}.")

        precio, stock = prod
        if cantidad > stock:
            raise ExceptionPersonalizada(f"Stock insuficiente. Disponible: {stock}.")

        total = precio * cantidad

        cursor.execute(
            "INSERT INTO t_venta (id_cliente, id_producto, cantidad, total) VALUES (%s, %s, %s, %s)",
            (id_cliente, id_producto, cantidad, total),
        )
        cursor.execute(
            "UPDATE t_producto SET unidades = unidades - %s WHERE id_producto = %s",
            (cantidad, id_producto),
        )
        conexion.commit()
        print(f"✔ Venta registrada. Total: ${total:.2f}")
        registrar("INSERT", "t_venta", f"cliente={id_cliente}, producto={id_producto}, cantidad={cantidad}, total={total}")
    except ExceptionPersonalizada:
        raise
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al insertar venta: {e}")
    finally:
        cerrar_recursos(conexion, cursor)

def listar_ventas():
    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        sql = """
            SELECT v.id_venta, c.nombre, p.producto, v.cantidad, v.total, v.fecha_venta
            FROM t_venta v
            JOIN t_cliente  c ON c.id_cliente  = v.id_cliente
            JOIN t_producto p ON p.id_producto = v.id_producto
            ORDER BY v.fecha_venta DESC
        """
        cursor.execute(sql)
        datos = cursor.fetchall()
        print("\n" + "-" * 80)
        print(f"{'ID':<5} {'CLIENTE':<20} {'PRODUCTO':<20} {'CANT':>5} {'TOTAL':>10} {'FECHA':<20}")
        print("-" * 80)
        for fila in datos:
            print(f"{fila[0]:<5} {fila[1]:<20} {fila[2]:<20} {fila[3]:>5} ${fila[4]:>9.2f} {str(fila[5]):<20}")
        print("-" * 80)
        print(f"Total registros: {len(datos)}\n")
    except Exception as e:
        raise ExceptionPersonalizada(f"Error al listar ventas: {e}")
    finally:
        cerrar_recursos(conexion, cursor)

def eliminar_venta():
    id_venta  = int(input("ID de la venta a eliminar: "))
    confirmar = input(f"¿Seguro que deseas eliminar la venta #{id_venta}? (s/n): ").strip().lower()

    if confirmar != "s":
        print("Operación cancelada.")
        return

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()

        cursor.execute(
            "SELECT id_producto, cantidad FROM t_venta WHERE id_venta = %s",
            (id_venta,),
        )
        venta = cursor.fetchone()
        if venta is None:
            print("No existe una venta con ese ID.")
            return

        id_producto, cantidad = venta
        cursor.execute("DELETE FROM t_venta WHERE id_venta = %s", (id_venta,))
        cursor.execute(
            "UPDATE t_producto SET unidades = unidades + %s WHERE id_producto = %s",
            (cantidad, id_producto),
        )
        conexion.commit()
        print("✔ Venta eliminada y stock repuesto.")
        registrar("DELETE", "t_venta", f"id={id_venta}")
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al eliminar venta: {e}")
    finally:
        cerrar_recursos(conexion, cursor)


def truncar_ventas():
    confirmar = input("¿Seguro que deseas TRUNCAR la tabla t_venta? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Operación cancelada.")
        return

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE t_venta")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conexion.commit()
        print("✔ Tabla t_venta truncada.")
        registrar("TRUNCATE", "t_venta", "Tabla vaciada por el usuario")
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al truncar ventas: {e}")
    finally:
        cerrar_recursos(conexion, cursor)
