from database.connection import get_connection


def obtener_productos():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT 
            p.proID,
            p.proNombre,
            p.proDescripcion,
            p.proPrecioVenta,
            c.catNombre,
            (
                SELECT imgRuta
                FROM TS_IMAGEN_PRODUCTO
                WHERE productoID = p.proID AND imgEsPrincipal = 1
                LIMIT 1
            ) AS imagen,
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
            ) AS precioDescuento,
            (
                SELECT IFNULL(SUM(l.lotCantidadDisponible), 0)
                FROM TS_LOTE l
                WHERE l.productoID = p.proID
            ) AS stockDisponible
        FROM TP_PRODUCTO p
        INNER JOIN TS_CATEGORIA c ON p.categoriaID = c.catID
        WHERE p.estadoProductoID = 1
        ORDER BY p.proID DESC
    """

    cursor.execute(query)
    productos = cursor.fetchall()

    cursor.close()
    connection.close()

    return productos


def obtener_producto_por_id(producto_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT 
            p.proID,
            p.proNombre,
            p.proDescripcion,
            p.proPrecioVenta,
            p.proFechaRegistro,
            c.catNombre,
            (
                SELECT imgRuta
                FROM TS_IMAGEN_PRODUCTO
                WHERE productoID = p.proID AND imgEsPrincipal = 1
                LIMIT 1
            ) AS imagen,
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
            ) AS precioDescuento,
            (
                SELECT IFNULL(SUM(l.lotCantidadDisponible), 0)
                FROM TS_LOTE l
                WHERE l.productoID = p.proID
            ) AS stockDisponible
        FROM TP_PRODUCTO p
        INNER JOIN TS_CATEGORIA c ON p.categoriaID = c.catID
        WHERE p.proID = %s
          AND p.estadoProductoID = 1
        LIMIT 1
    """

    cursor.execute(query, (producto_id,))
    producto = cursor.fetchone()

    cursor.close()
    connection.close()

    return producto


def obtener_imagenes_producto(producto_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT 
            imgID,
            imgRuta,
            imgEsPrincipal
        FROM TS_IMAGEN_PRODUCTO
        WHERE productoID = %s
        ORDER BY imgEsPrincipal DESC, imgID ASC
    """

    cursor.execute(query, (producto_id,))
    imagenes = cursor.fetchall()

    cursor.close()
    connection.close()

    return imagenes


def obtener_producto_simple_por_id(producto_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT 
            p.proID,
            p.proNombre,
            p.proPrecioVenta,
            p.estadoProductoID,
            (
                SELECT IFNULL(SUM(l.lotCantidadDisponible), 0)
                FROM TS_LOTE l
                WHERE l.productoID = p.proID
            ) AS stockDisponible
        FROM TP_PRODUCTO p
        WHERE p.proID = %s
        LIMIT 1
    """

    cursor.execute(query, (producto_id,))
    producto = cursor.fetchone()

    cursor.close()
    connection.close()

    return producto