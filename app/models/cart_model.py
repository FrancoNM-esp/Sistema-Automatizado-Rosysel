from database.connection import get_connection


def obtener_carrito_activo(usuario_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT carID
        FROM TP_CARRITO
        WHERE usuarioID = %s AND estadoCarritoID = 1
        LIMIT 1
    """
    cursor.execute(query, (usuario_id,))
    carrito = cursor.fetchone()

    cursor.close()
    connection.close()

    return carrito


def crear_carrito(usuario_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor()

    query = """
        INSERT INTO TP_CARRITO (usuarioID, estadoCarritoID)
        VALUES (%s, 1)
    """

    try:
        cursor.execute(query, (usuario_id,))
        connection.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Error al crear carrito: {e}")
        connection.rollback()
        return None
    finally:
        cursor.close()
        connection.close()


def obtener_o_crear_carrito_activo(usuario_id):
    carrito = obtener_carrito_activo(usuario_id)
    if carrito:
        return carrito["carID"]
    return crear_carrito(usuario_id)


def obtener_detalle_carrito(carrito_id, producto_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT decID, decCantidad, decPrecioUnitario, decSubtotal
        FROM TP_DETALLE_CARRITO
        WHERE carritoID = %s AND productoID = %s
        LIMIT 1
    """
    cursor.execute(query, (carrito_id, producto_id))
    detalle = cursor.fetchone()

    cursor.close()
    connection.close()

    return detalle


def obtener_detalle_por_id(dec_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT decID, carritoID, productoID, decCantidad, decPrecioUnitario, decSubtotal
        FROM TP_DETALLE_CARRITO
        WHERE decID = %s
        LIMIT 1
    """
    cursor.execute(query, (dec_id,))
    detalle = cursor.fetchone()

    cursor.close()
    connection.close()

    return detalle


def obtener_stock_disponible_producto(producto_id):
    connection = get_connection()
    if not connection:
        return 0

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT IFNULL(SUM(lotCantidadDisponible), 0) AS stockDisponible
        FROM TS_LOTE
        WHERE productoID = %s
    """
    cursor.execute(query, (producto_id,))
    resultado = cursor.fetchone()

    cursor.close()
    connection.close()

    return int(resultado["stockDisponible"]) if resultado and resultado["stockDisponible"] is not None else 0


def obtener_precio_actual_producto(producto_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            p.proID,
            p.proPrecioVenta,
            (
                SELECT pr.promPorcentaje
                FROM TP_PROMOCION pr
                WHERE pr.productoID = p.proID
                  AND pr.estadoPromocionID = 1
                  AND CURDATE() BETWEEN pr.promFechaInicio AND pr.promFechaFin
                LIMIT 1
            ) AS promPorcentaje,
            (
                SELECT ROUND(
                    p.proPrecioVenta - (p.proPrecioVenta * pr.promPorcentaje / 100), 2
                )
                FROM TP_PROMOCION pr
                WHERE pr.productoID = p.proID
                  AND pr.estadoPromocionID = 1
                  AND CURDATE() BETWEEN pr.promFechaInicio AND pr.promFechaFin
                LIMIT 1
            ) AS precioDescuento
        FROM TP_PRODUCTO p
        WHERE p.proID = %s
        LIMIT 1
    """

    cursor.execute(query, (producto_id,))
    producto = cursor.fetchone()

    cursor.close()
    connection.close()

    return producto


def agregar_producto_nuevo_al_carrito(carrito_id, producto_id, cantidad, precio_unitario):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()
    subtotal = int(cantidad) * float(precio_unitario)

    query = """
        INSERT INTO TP_DETALLE_CARRITO (
            carritoID,
            productoID,
            decCantidad,
            decPrecioUnitario,
            decSubtotal
        )
        VALUES (%s, %s, %s, %s, %s)
    """

    try:
        cursor.execute(query, (carrito_id, producto_id, cantidad, precio_unitario, subtotal))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al agregar producto nuevo al carrito: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def actualizar_detalle_carrito(dec_id, nueva_cantidad, precio_unitario):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()
    subtotal = int(nueva_cantidad) * float(precio_unitario)

    query = """
        UPDATE TP_DETALLE_CARRITO
        SET decCantidad = %s,
            decPrecioUnitario = %s,
            decSubtotal = %s
        WHERE decID = %s
    """

    try:
        cursor.execute(query, (nueva_cantidad, precio_unitario, subtotal, dec_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar carrito: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def obtener_productos_del_carrito(usuario_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            dc.decID,
            dc.decCantidad,
            dc.decPrecioUnitario,
            dc.decSubtotal,
            p.proID,
            p.proNombre,
            p.proDescripcion,
            p.proPrecioVenta,
            (
                SELECT pr.promPorcentaje
                FROM TP_PROMOCION pr
                WHERE pr.productoID = p.proID
                  AND pr.estadoPromocionID = 1
                  AND CURDATE() BETWEEN pr.promFechaInicio AND pr.promFechaFin
                LIMIT 1
            ) AS promPorcentaje,
            (
                SELECT imgRuta
                FROM TS_IMAGEN_PRODUCTO
                WHERE productoID = p.proID AND imgEsPrincipal = 1
                LIMIT 1
            ) AS imagen,
            (
                SELECT IFNULL(SUM(lotCantidadDisponible), 0)
                FROM TS_LOTE
                WHERE productoID = p.proID
            ) AS stockDisponible
        FROM TP_CARRITO c
        INNER JOIN TP_DETALLE_CARRITO dc ON c.carID = dc.carritoID
        INNER JOIN TP_PRODUCTO p ON dc.productoID = p.proID
        WHERE c.usuarioID = %s
          AND c.estadoCarritoID = 1
        ORDER BY dc.decID DESC
    """

    cursor.execute(query, (usuario_id,))
    productos = cursor.fetchall()

    cursor.close()
    connection.close()

    return productos


def contar_items_carrito(usuario_id):
    connection = get_connection()
    if not connection:
        return 0

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT IFNULL(SUM(dc.decCantidad), 0) AS totalItems
        FROM TP_CARRITO c
        INNER JOIN TP_DETALLE_CARRITO dc ON c.carID = dc.carritoID
        WHERE c.usuarioID = %s
          AND c.estadoCarritoID = 1
    """

    cursor.execute(query, (usuario_id,))
    resultado = cursor.fetchone()

    cursor.close()
    connection.close()

    return int(resultado["totalItems"]) if resultado and resultado["totalItems"] is not None else 0


def eliminar_producto_del_carrito(dec_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = "DELETE FROM TP_DETALLE_CARRITO WHERE decID = %s"

    try:
        cursor.execute(query, (dec_id,))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar producto del carrito: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def sincronizar_precios_carrito(usuario_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            dc.decID,
            dc.decCantidad,
            p.proID,
            p.proPrecioVenta,
            (
                SELECT ROUND(
                    p.proPrecioVenta - (p.proPrecioVenta * pr.promPorcentaje / 100), 2
                )
                FROM TP_PROMOCION pr
                WHERE pr.productoID = p.proID
                  AND pr.estadoPromocionID = 1
                  AND CURDATE() BETWEEN pr.promFechaInicio AND pr.promFechaFin
                LIMIT 1
            ) AS precioDescuento
        FROM TP_CARRITO c
        INNER JOIN TP_DETALLE_CARRITO dc ON c.carID = dc.carritoID
        INNER JOIN TP_PRODUCTO p ON dc.productoID = p.proID
        WHERE c.usuarioID = %s
          AND c.estadoCarritoID = 1
    """

    cursor.execute(query, (usuario_id,))
    detalles = cursor.fetchall()

    try:
        cursor_update = connection.cursor()

        for item in detalles:
            precio_unitario = (
                float(item["precioDescuento"])
                if item["precioDescuento"] is not None
                else float(item["proPrecioVenta"])
            )

            subtotal = precio_unitario * int(item["decCantidad"])

            update_query = """
                UPDATE TP_DETALLE_CARRITO
                SET decPrecioUnitario = %s,
                    decSubtotal = %s
                WHERE decID = %s
            """
            cursor_update.execute(update_query, (precio_unitario, subtotal, item["decID"]))

        connection.commit()
        cursor_update.close()
        return True

    except Exception as e:
        print(f"Error al sincronizar precios del carrito: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()