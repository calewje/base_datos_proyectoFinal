from conexion import obtener_conexion, cerrar_recursos
from ExceptionPersonalizada import ExceptionPersonalizada
from logger import registrar

def _validar_cliente(nombre, correo, telefono):
    if not nombre.strip():
        raise ExceptionPersonalizada("El nombre no puede ir vacío.")
    if "@" not in correo or "." not in correo:
        raise ExceptionPersonalizada("Correo electrónico inválido.")
    if not telefono.strip().replace("+", "").replace("-", "").isdigit():
        raise ExceptionPersonalizada("El teléfono debe contener solo dígitos (o + / -).")


def insertar_cliente():
    nombre   = input("Nombre del cliente    : ").strip()
    correo   = input("Correo electrónico    : ").strip()
    telefono = input("Teléfono              : ").strip()

    _validar_cliente(nombre, correo, telefono)

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        sql      = "INSERT INTO t_cliente (nombre, correo, telefono) VALUES (%s, %s, %s)"
        cursor.execute(sql, (nombre, correo, telefono))
        conexion.commit()
        print("✔ Cliente insertado correctamente.")
        registrar("INSERT", "t_cliente", f"nombre={nombre}, correo={correo}")
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al insertar cliente: {e}")
    finally:
        cerrar_recursos(conexion, cursor)

def listar_clientes():
    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute("SELECT * FROM t_cliente")
        datos = cursor.fetchall()
        print("\n" + "-" * 65)
        print(f"{'ID':<5} {'NOMBRE':<25} {'CORREO':<25} {'TELÉFONO':<12}")
        print("-" * 65)
        for fila in datos:
            print(f"{fila[0]:<5} {fila[1]:<25} {fila[2]:<25} {fila[3]:<12}")
        print("-" * 65)
        print(f"Total registros: {len(datos)}\n")
    except Exception as e:
        raise ExceptionPersonalizada(f"Error al listar clientes: {e}")
    finally:
        cerrar_recursos(conexion, cursor)


def actualizar_cliente():
    id_cliente = int(input("ID del cliente a modificar: "))

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute("SELECT nombre, correo, telefono FROM t_cliente WHERE id_cliente = %s", (id_cliente,))
        fila = cursor.fetchone()

        if fila is None:
            print("No existe un cliente con ese ID.")
            return

        nombre_act, correo_act, tel_act = fila
        print("(Deja en blanco para mantener el valor actual)")

        nombre   = input(f"Nombre   [{nombre_act}]: ").strip() or nombre_act
        correo   = input(f"Correo   [{correo_act}]: ").strip() or correo_act
        telefono = input(f"Teléfono [{tel_act}]  : ").strip() or tel_act

        _validar_cliente(nombre, correo, telefono)

        sql = "UPDATE t_cliente SET nombre=%s, correo=%s, telefono=%s WHERE id_cliente=%s"
        cursor.execute(sql, (nombre, correo, telefono, id_cliente))
        conexion.commit()
        print("✔ Cliente actualizado correctamente.")
        registrar("UPDATE", "t_cliente", f"id={id_cliente}, nombre={nombre}, correo={correo}")
    except ExceptionPersonalizada:
        raise
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al actualizar cliente: {e}")
    finally:
        cerrar_recursos(conexion, cursor)


def eliminar_cliente():
    id_cliente = int(input("ID del cliente a eliminar: "))
    confirmar  = input(f"¿Seguro que deseas eliminar el cliente #{id_cliente}? (s/n): ").strip().lower()

    if confirmar != "s":
        print("Operación cancelada.")
        return

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute("DELETE FROM t_cliente WHERE id_cliente = %s", (id_cliente,))
        conexion.commit()
        print("✔ Cliente eliminado correctamente.")
        registrar("DELETE", "t_cliente", f"id={id_cliente}")
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al eliminar cliente: {e}")
    finally:
        cerrar_recursos(conexion, cursor)

def truncar_clientes():
    confirmar = input("¿Seguro que deseas TRUNCAR la tabla t_cliente? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Operación cancelada.")
        return

    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE t_cliente")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conexion.commit()
        print("✔ Tabla t_cliente truncada.")
        registrar("TRUNCATE", "t_cliente", "Tabla vaciada por el usuario")
    except Exception as e:
        if conexion:
            conexion.rollback()
        raise ExceptionPersonalizada(f"Error al truncar clientes: {e}")
    finally:
        cerrar_recursos(conexion, cursor)
