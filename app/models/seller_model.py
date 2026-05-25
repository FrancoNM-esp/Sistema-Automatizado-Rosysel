from database.connection import get_connection


def obtener_ventas_para_vendedor():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            v.venID,
            v.venTotal,
            v.venFechaRegistro,
            u.usuNombres,
            u.usuApellidoPaterno,
            u.usuApellidoMaterno,
            te.tenNombre AS tipoEntrega,
            ee.eseEstado AS estadoEnvio,
            ev.envCodigoRastreo,
            ev.envCodigoRecojo
        FROM TP_VENTA v
        INNER JOIN TP_USUARIO u ON v.usuarioID = u.usuID
        INNER JOIN TS_TIPO_ENTREGA te ON v.tipoEntregaID = te.tenID
        LEFT JOIN TP_ENTREGA_VENTA ev ON v.venID = ev.ventaID
        LEFT JOIN TS_ESTADO_ENVIO ee ON ev.estadoEnvioID = ee.eseID
        ORDER BY v.venID DESC
    """

    cursor.execute(query)
    ventas = cursor.fetchall()

    cursor.close()
    connection.close()

    return ventas


def obtener_venta_detalle_para_vendedor(venta_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            v.venID,
            v.venTotal,
            v.venFechaRegistro,
            u.usuNombres,
            u.usuApellidoPaterno,
            u.usuApellidoMaterno,
            u.usuCorreo,
            te.tenNombre AS tipoEntrega,
            ev.envID,
            ev.estadoEnvioID,
            ee.eseEstado AS estadoEnvio,
            ev.empresaDeliveryID,
            ev.envDniDestinatario,
            ev.envNombresDestinatario,
            ev.envApellidoPaternoDestinatario,
            ev.envApellidoMaternoDestinatario,
            ev.envTelefonoDestinatario,
            ev.envDireccion,
            ev.envReferencia,
            ev.envAgenciaRecojo,
            ev.envCodigoRastreo,
            ev.envCodigoRecojo,
            ev.envImagenEvidencia,
            ev.envMensajeVendedor
        FROM TP_VENTA v
        INNER JOIN TP_USUARIO u ON v.usuarioID = u.usuID
        INNER JOIN TS_TIPO_ENTREGA te ON v.tipoEntregaID = te.tenID
        LEFT JOIN TP_ENTREGA_VENTA ev ON v.venID = ev.ventaID
        LEFT JOIN TS_ESTADO_ENVIO ee ON ev.estadoEnvioID = ee.eseID
        WHERE v.venID = %s
        LIMIT 1
    """

    cursor.execute(query, (venta_id,))
    venta = cursor.fetchone()

    cursor.close()
    connection.close()

    return venta


def obtener_productos_de_venta(venta_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            p.proNombre,
            dv.devCantidad,
            dv.devPrecioVenta,
            dv.devSubtotal
        FROM TP_DETALLE_VENTA dv
        INNER JOIN TP_PRODUCTO p ON dv.productoID = p.proID
        WHERE dv.ventaID = %s
        ORDER BY dv.devID ASC
    """

    cursor.execute(query, (venta_id,))
    productos = cursor.fetchall()

    cursor.close()
    connection.close()

    return productos


def actualizar_entrega_vendedor(
    venta_id,
    estado_envio_id,
    codigo_rastreo,
    codigo_recojo,
    imagen_evidencia,
    mensaje_vendedor
):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TP_ENTREGA_VENTA
        SET
            estadoEnvioID = %s,
            envCodigoRastreo = %s,
            envCodigoRecojo = %s,
            envImagenEvidencia = %s,
            envMensajeVendedor = %s
        WHERE ventaID = %s
    """

    try:
        cursor.execute(
            query,
            (
                estado_envio_id,
                codigo_rastreo,
                codigo_recojo,
                imagen_evidencia,
                mensaje_vendedor,
                venta_id
            )
        )
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar entrega: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()