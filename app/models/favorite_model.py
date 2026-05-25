from database.connection import get_connection


def buscar_favorito(usuario_id, producto_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT favID
        FROM TP_FAVORITO
        WHERE usuarioID = %s AND productoID = %s
        LIMIT 1
    """

    cursor.execute(query, (usuario_id, producto_id))
    favorito = cursor.fetchone()

    cursor.close()
    connection.close()

    return favorito


def agregar_favorito(usuario_id, producto_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        INSERT INTO TP_FAVORITO (usuarioID, productoID)
        VALUES (%s, %s)
    """

    try:
        cursor.execute(query, (usuario_id, producto_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al agregar favorito: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def obtener_favoritos_por_usuario(usuario_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            f.favID,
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
                SELECT ROUND(p.proPrecioVenta - (p.proPrecioVenta * pr.promPorcentaje / 100), 2)
                FROM TP_PROMOCION pr
                WHERE pr.productoID = p.proID
                AND pr.estadoPromocionID = 1
                AND CURDATE() BETWEEN pr.promFechaInicio AND pr.promFechaFin
                LIMIT 1
            ) AS precioDescuento
        FROM TP_FAVORITO f
        INNER JOIN TP_PRODUCTO p ON f.productoID = p.proID
        INNER JOIN TS_CATEGORIA c ON p.categoriaID = c.catID
        WHERE f.usuarioID = %s
        ORDER BY f.favID DESC
    """

    cursor.execute(query, (usuario_id,))
    favoritos = cursor.fetchall()

    cursor.close()
    connection.close()

    return favoritos


def eliminar_favorito(fav_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = "DELETE FROM TP_FAVORITO WHERE favID = %s"

    try:
        cursor.execute(query, (fav_id,))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar favorito: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()