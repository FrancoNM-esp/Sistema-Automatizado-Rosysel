from database.connection import get_connection


def contar_comprobantes_por_tipo(tipo_comprobante_id):
    connection = get_connection()
    if not connection:
        return 0

    cursor = connection.cursor()

    query = """
        SELECT COUNT(*)
        FROM TP_COMPROBANTE
        WHERE tipoComprobanteID = %s
    """
    cursor.execute(query, (tipo_comprobante_id,))
    total = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return total


def generar_numero_boleta():
    total = contar_comprobantes_por_tipo(1) + 1
    return f"B001-{str(total).zfill(6)}"


def generar_numero_factura():
    total = contar_comprobantes_por_tipo(2) + 1
    return f"F001-{str(total).zfill(6)}"


def obtener_comprobante_por_venta(venta_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            c.comID,
            c.comNumero,
            c.comRuc,
            c.comRazonSocial,
            c.tipoComprobanteID,
            t.tcoNombre
        FROM TP_COMPROBANTE c
        INNER JOIN TS_TIPO_COMPROBANTE t ON c.tipoComprobanteID = t.tcoID
        WHERE c.ventaID = %s
        LIMIT 1
    """
    cursor.execute(query, (venta_id,))
    comprobante = cursor.fetchone()

    cursor.close()
    connection.close()

    return comprobante


def registrar_boleta(venta_id):
    comprobante_existente = obtener_comprobante_por_venta(venta_id)

    if comprobante_existente:
        return comprobante_existente

    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor()

    numero = generar_numero_boleta()

    query = """
        INSERT INTO TP_COMPROBANTE (
            ventaID,
            tipoComprobanteID,
            comNumero
        )
        VALUES (%s, %s, %s)
    """

    try:
        cursor.execute(query, (venta_id, 1, numero))
        connection.commit()

        return {
            "tipoComprobanteID": 1,
            "tcoNombre": "Boleta",
            "comNumero": numero,
            "comRuc": None,
            "comRazonSocial": None
        }
    except Exception as e:
        print(f"Error al registrar boleta: {e}")
        connection.rollback()
        return None
    finally:
        cursor.close()
        connection.close()


def registrar_factura(venta_id, ruc, razon_social):
    comprobante_existente = obtener_comprobante_por_venta(venta_id)

    if comprobante_existente:
        return comprobante_existente

    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor()

    numero = generar_numero_factura()

    query = """
        INSERT INTO TP_COMPROBANTE (
            ventaID,
            tipoComprobanteID,
            comNumero,
            comRuc,
            comRazonSocial
        )
        VALUES (%s, %s, %s, %s, %s)
    """

    try:
        cursor.execute(query, (venta_id, 2, numero, ruc, razon_social))
        connection.commit()

        return {
            "tipoComprobanteID": 2,
            "tcoNombre": "Factura",
            "comNumero": numero,
            "comRuc": ruc,
            "comRazonSocial": razon_social
        }
    except Exception as e:
        print(f"Error al registrar factura: {e}")
        connection.rollback()
        return None
    finally:
        cursor.close()
        connection.close()