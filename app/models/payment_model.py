from database.connection import get_connection


def registrar_pago(venta_id, metodo_pago_id, monto, numero_operacion, imagen_comprobante=None):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        INSERT INTO TP_PAGO (
            ventaID,
            metodoPagoID,
            estadoPagoID,
            pagMonto,
            pagNumeroOperacion,
            pagImagenComprobante
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    try:
        cursor.execute(
            query,
            (venta_id, metodo_pago_id, 2, monto, numero_operacion, imagen_comprobante)
        )
        connection.commit()
        return True
    except Exception as e:
        print(f"Error pago: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def obtener_total_venta(venta_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            v.venID,
            v.venTotal,
            v.venFechaRegistro,
            te.tenNombre AS tipoEntrega,
            (
                SELECT telTelefono
                FROM TS_TELEFONO
                WHERE usuarioID = v.usuarioID
                ORDER BY telPrincipal DESC, telID DESC
                LIMIT 1
            ) AS telefono,
            (
                SELECT dirDireccion
                FROM TS_DIRECCION
                WHERE usuarioID = v.usuarioID
                ORDER BY dirPrincipal DESC, dirID DESC
                LIMIT 1
            ) AS direccion
        FROM TP_VENTA v
        INNER JOIN TS_TIPO_ENTREGA te ON v.tipoEntregaID = te.tenID
        WHERE v.venID = %s
        LIMIT 1
    """

    cursor.execute(query, (venta_id,))
    venta = cursor.fetchone()

    cursor.close()
    connection.close()

    return venta