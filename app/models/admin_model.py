from database.connection import get_connection


def obtener_resumen_dashboard():
    connection = get_connection()
    if not connection:
        return {
            "totalUsuarios": 0,
            "totalProductos": 0,
            "totalVentas": 0,
            "totalIngresos": 0
        }

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            (SELECT COUNT(*) FROM TP_USUARIO) AS totalUsuarios,
            (SELECT COUNT(*) FROM TP_PRODUCTO) AS totalProductos,
            (SELECT COUNT(*) FROM TP_VENTA) AS totalVentas,
            (SELECT IFNULL(SUM(venTotal), 0) FROM TP_VENTA) AS totalIngresos
    """

    cursor.execute(query)
    data = cursor.fetchone()

    cursor.close()
    connection.close()

    return data


def obtener_usuarios():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            u.usuID,
            u.usuUserName,
            u.usuCorreo,
            u.usuNombres,
            u.usuApellidoPaterno,
            u.usuApellidoMaterno,
            r.rolNombre,
            e.esuEstado
        FROM TP_USUARIO u
        INNER JOIN TS_ROLES r ON u.rolesID = r.rolID
        INNER JOIN TS_ESTADO_USUARIO e ON u.estadoUsuarioID = e.esuID
        ORDER BY u.usuID DESC
    """

    cursor.execute(query)
    data = cursor.fetchall()

    cursor.close()
    connection.close()

    return data


def obtener_ventas():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            v.venID,
            v.venTotal,
            v.venSubtotal,
            v.venCostoDelivery,
            v.venFechaRegistro,
            u.usuNombres,
            u.usuApellidoPaterno,
            te.tenNombre AS tipoEntrega,
            ev.esvEstado AS estadoVenta
        FROM TP_VENTA v
        INNER JOIN TP_USUARIO u ON v.usuarioID = u.usuID
        INNER JOIN TS_TIPO_ENTREGA te ON v.tipoEntregaID = te.tenID
        INNER JOIN TS_ESTADO_VENTA ev ON v.estadoVentaID = ev.esvID
        ORDER BY v.venID DESC
    """

    cursor.execute(query)
    data = cursor.fetchall()

    cursor.close()
    connection.close()

    return data


def obtener_productos():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            p.proID,
            p.proNombre,
            p.proPrecioVenta,
            c.catNombre,
            ep.espEstado,
            (
                SELECT imgRuta
                FROM TS_IMAGEN_PRODUCTO
                WHERE productoID = p.proID AND imgEsPrincipal = 1
                LIMIT 1
            ) AS imagen
        FROM TP_PRODUCTO p
        INNER JOIN TS_CATEGORIA c ON p.categoriaID = c.catID
        INNER JOIN TS_ESTADO_PRODUCTO ep ON p.estadoProductoID = ep.espID
        ORDER BY p.proID DESC
    """

    cursor.execute(query)
    data = cursor.fetchall()

    cursor.close()
    connection.close()

    return data


def obtener_ventas_recientes(limit=5):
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
            u.usuApellidoPaterno
        FROM TP_VENTA v
        INNER JOIN TP_USUARIO u ON v.usuarioID = u.usuID
        ORDER BY v.venID DESC
        LIMIT %s
    """

    cursor.execute(query, (limit,))
    data = cursor.fetchall()

    cursor.close()
    connection.close()

    return data


def obtener_ventas_por_mes():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            DATE_FORMAT(venFechaRegistro, '%Y-%m') AS mes,
            COUNT(*) AS totalVentas,
            IFNULL(SUM(venTotal), 0) AS totalIngresos
        FROM TP_VENTA
        GROUP BY DATE_FORMAT(venFechaRegistro, '%Y-%m')
        ORDER BY mes ASC
    """

    cursor.execute(query)
    data = cursor.fetchall()

    cursor.close()
    connection.close()

    return data


def obtener_productos_por_categoria():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            c.catNombre,
            COUNT(*) AS total
        FROM TP_PRODUCTO p
        INNER JOIN TS_CATEGORIA c ON p.categoriaID = c.catID
        GROUP BY c.catNombre
        ORDER BY total DESC, c.catNombre ASC
    """

    cursor.execute(query)
    data = cursor.fetchall()

    cursor.close()
    connection.close()

    return data

def insertar_producto(nombre, descripcion, precio, categoria, imagen):
    conn = get_connection()
    if not conn:
        return False

    cursor = conn.cursor()

    try:
        query_producto = """
            INSERT INTO TP_PRODUCTO (
                proNombre,
                proDescripcion,
                categoriaID,
                proPrecioVenta,
                estadoProductoID
            )
            VALUES (%s, %s, %s, %s, %s)
        """

        cursor.execute(query_producto, (nombre, descripcion, categoria, precio, 1))

        producto_id = cursor.lastrowid

        query_imagen = """
            INSERT INTO TS_IMAGEN_PRODUCTO (
                productoID,
                imgRuta,
                imgEsPrincipal
            )
            VALUES (%s, %s, %s)
        """

        cursor.execute(query_imagen, (producto_id, imagen, 1))

        conn.commit()
        return True

    except Exception as e:
        print(f"Error al insertar producto: {e}")
        conn.rollback()
        return False

    finally:
        cursor.close()
        conn.close()

def obtener_producto_por_id_admin(producto_id):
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
            p.categoriaID,
            p.estadoProductoID,
            (
                SELECT imgRuta
                FROM TS_IMAGEN_PRODUCTO
                WHERE productoID = p.proID AND imgEsPrincipal = 1
                LIMIT 1
            ) AS imagen
        FROM TP_PRODUCTO p
        WHERE p.proID = %s
        LIMIT 1
    """

    cursor.execute(query, (producto_id,))
    producto = cursor.fetchone()

    cursor.close()
    connection.close()

    return producto


def actualizar_producto_admin(producto_id, nombre, descripcion, precio, categoria):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TP_PRODUCTO
        SET
            proNombre = %s,
            proDescripcion = %s,
            proPrecioVenta = %s,
            categoriaID = %s
        WHERE proID = %s
    """

    try:
        cursor.execute(query, (nombre, descripcion, precio, categoria, producto_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar producto: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def actualizar_imagen_principal_producto(producto_id, ruta_imagen):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        query_buscar = """
            SELECT imgID
            FROM TS_IMAGEN_PRODUCTO
            WHERE productoID = %s AND imgEsPrincipal = 1
            LIMIT 1
        """
        cursor.execute(query_buscar, (producto_id,))
        imagen = cursor.fetchone()

        if imagen:
            query_update = """
                UPDATE TS_IMAGEN_PRODUCTO
                SET imgRuta = %s
                WHERE imgID = %s
            """
            cursor.execute(query_update, (ruta_imagen, imagen[0]))
        else:
            query_insert = """
                INSERT INTO TS_IMAGEN_PRODUCTO (productoID, imgRuta, imgEsPrincipal)
                VALUES (%s, %s, %s)
            """
            cursor.execute(query_insert, (producto_id, ruta_imagen, 1))

        connection.commit()
        return True

    except Exception as e:
        print(f"Error al actualizar imagen del producto: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()

def cambiar_estado_producto(producto_id, nuevo_estado_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TP_PRODUCTO
        SET estadoProductoID = %s
        WHERE proID = %s
    """

    try:
        cursor.execute(query, (nuevo_estado_id, producto_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al cambiar estado del producto: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()

def obtener_detalle_venta_admin(venta_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            v.venID,
            v.usuarioID,
            v.venSubtotal,
            v.venCostoDelivery,
            v.venTotal,
            v.venFechaRegistro,

            u.usuUserName,
            u.usuNombres,
            u.usuApellidoPaterno,
            u.usuApellidoMaterno,
            u.usuCorreo,
            u.usuDNI,

            te.tenNombre AS tipoEntrega,
            ev.esvEstado AS estadoVenta,

            ee.eseEstado AS estadoEnvio,

            ent.envDniDestinatario,
            ent.envNombresDestinatario,
            ent.envApellidoPaternoDestinatario,
            ent.envApellidoMaternoDestinatario,
            ent.envTelefonoDestinatario,
            ent.envDireccion,
            ent.envReferencia,
            ent.envAgenciaRecojo,
            ent.envCodigoRastreo,
            ent.envCodigoRecojo,
            ent.envMensajeVendedor,
            ent.envImagenEvidencia,

            p.pagNumeroOperacion,
            p.pagMonto,
            p.pagImagenComprobante,

            mp.mpNombre AS metodoPago,
            ep.espagEstado AS estadoPago,

            c.comNumero,
            tc.tcoNombre AS tipoComprobante,
            c.comRuc,
            c.comRazonSocial
        FROM TP_VENTA v
        INNER JOIN TP_USUARIO u ON v.usuarioID = u.usuID
        INNER JOIN TS_TIPO_ENTREGA te ON v.tipoEntregaID = te.tenID
        INNER JOIN TS_ESTADO_VENTA ev ON v.estadoVentaID = ev.esvID
        LEFT JOIN TP_ENTREGA_VENTA ent ON v.venID = ent.ventaID
        LEFT JOIN TS_ESTADO_ENVIO ee ON ent.estadoEnvioID = ee.eseID
        LEFT JOIN TP_PAGO p ON v.venID = p.ventaID
        LEFT JOIN TS_METODO_PAGO mp ON p.metodoPagoID = mp.mpID
        LEFT JOIN TS_ESTADO_PAGO ep ON p.estadoPagoID = ep.espagID
        LEFT JOIN TP_COMPROBANTE c ON v.venID = c.ventaID
        LEFT JOIN TS_TIPO_COMPROBANTE tc ON c.tipoComprobanteID = tc.tcoID
        WHERE v.venID = %s
        LIMIT 1
    """

    cursor.execute(query, (venta_id,))
    venta = cursor.fetchone()

    cursor.close()
    connection.close()

    return venta


def obtener_detalle_productos_venta_admin(venta_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            dv.devID,
            dv.devCantidad,
            dv.devPrecioVenta,
            dv.devSubtotal,
            p.proNombre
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


def obtener_historial_cliente_admin(usuario_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            v.venID,
            v.venTotal,
            v.venFechaRegistro,
            te.tenNombre AS tipoEntrega,
            ev.esvEstado AS estadoVenta
        FROM TP_VENTA v
        INNER JOIN TS_TIPO_ENTREGA te ON v.tipoEntregaID = te.tenID
        INNER JOIN TS_ESTADO_VENTA ev ON v.estadoVentaID = ev.esvID
        WHERE v.usuarioID = %s
        ORDER BY v.venID DESC
    """

    cursor.execute(query, (usuario_id,))
    historial = cursor.fetchall()

    cursor.close()
    connection.close()

    return historial

def obtener_estados_venta():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT esvID, esvEstado
        FROM TS_ESTADO_VENTA
        ORDER BY esvID ASC
    """

    cursor.execute(query)
    estados = cursor.fetchall()

    cursor.close()
    connection.close()

    return estados


def obtener_estados_pago():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT espagID, espagEstado
        FROM TS_ESTADO_PAGO
        ORDER BY espagID ASC
    """

    cursor.execute(query)
    estados = cursor.fetchall()

    cursor.close()
    connection.close()

    return estados


def obtener_estados_envio():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT eseID, eseEstado
        FROM TS_ESTADO_ENVIO
        ORDER BY eseID ASC
    """

    cursor.execute(query)
    estados = cursor.fetchall()

    cursor.close()
    connection.close()

    return estados


def actualizar_estado_venta_admin(venta_id, estado_venta_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TP_VENTA
        SET estadoVentaID = %s
        WHERE venID = %s
    """

    try:
        cursor.execute(query, (estado_venta_id, venta_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar estado de venta: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def actualizar_estado_pago_admin(venta_id, estado_pago_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TP_PAGO
        SET estadoPagoID = %s
        WHERE ventaID = %s
    """

    try:
        cursor.execute(query, (estado_pago_id, venta_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar estado de pago: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def actualizar_estado_envio_admin(venta_id, estado_envio_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TP_ENTREGA_VENTA
        SET estadoEnvioID = %s
        WHERE ventaID = %s
    """

    try:
        cursor.execute(query, (estado_envio_id, venta_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar estado de envío: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()

def cambiar_estado_usuario(usuario_id, nuevo_estado_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TP_USUARIO
        SET estadoUsuarioID = %s
        WHERE usuID = %s
    """

    try:
        cursor.execute(query, (nuevo_estado_id, usuario_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al cambiar estado del usuario: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()

def actualizar_datos_delivery_admin(
    venta_id,
    direccion,
    referencia,
    agencia_recojo,
    codigo_rastreo,
    codigo_recojo,
    mensaje_vendedor,
    imagen_evidencia=None
):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        if imagen_evidencia:
            query = """
                UPDATE TP_ENTREGA_VENTA
                SET
                    envDireccion = %s,
                    envReferencia = %s,
                    envAgenciaRecojo = %s,
                    envCodigoRastreo = %s,
                    envCodigoRecojo = %s,
                    envMensajeVendedor = %s,
                    envImagenEvidencia = %s
                WHERE ventaID = %s
            """
            cursor.execute(
                query,
                (
                    direccion,
                    referencia,
                    agencia_recojo,
                    codigo_rastreo,
                    codigo_recojo,
                    mensaje_vendedor,
                    imagen_evidencia,
                    venta_id
                )
            )
        else:
            query = """
                UPDATE TP_ENTREGA_VENTA
                SET
                    envDireccion = %s,
                    envReferencia = %s,
                    envAgenciaRecojo = %s,
                    envCodigoRastreo = %s,
                    envCodigoRecojo = %s,
                    envMensajeVendedor = %s
                WHERE ventaID = %s
            """
            cursor.execute(
                query,
                (
                    direccion,
                    referencia,
                    agencia_recojo,
                    codigo_rastreo,
                    codigo_recojo,
                    mensaje_vendedor,
                    venta_id
                )
            )

        connection.commit()
        return True

    except Exception as e:
        print(f"Error al actualizar delivery admin: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()

def obtener_usuario_detalle_admin(usuario_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            u.usuID,
            u.usuUserName,
            u.usuNombres,
            u.usuApellidoPaterno,
            u.usuApellidoMaterno,
            u.usuCorreo,
            u.usuDNI,
            u.usuFechaNacimiento,
            r.rolNombre,
            e.esuEstado,
            (
                SELECT COUNT(*)
                FROM TP_VENTA v
                WHERE v.usuarioID = u.usuID
            ) AS totalCompras,
            (
                SELECT IFNULL(SUM(v.venTotal), 0)
                FROM TP_VENTA v
                WHERE v.usuarioID = u.usuID
            ) AS totalGastado
        FROM TP_USUARIO u
        INNER JOIN TS_ROLES r ON u.rolesID = r.rolID
        INNER JOIN TS_ESTADO_USUARIO e ON u.estadoUsuarioID = e.esuID
        WHERE u.usuID = %s
        LIMIT 1
    """

    cursor.execute(query, (usuario_id,))
    usuario = cursor.fetchone()

    cursor.close()
    connection.close()

    return usuario


def obtener_historial_usuario_admin(usuario_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            v.venID,
            v.venTotal,
            v.venFechaRegistro,
            te.tenNombre AS tipoEntrega,
            ev.esvEstado AS estadoVenta
        FROM TP_VENTA v
        INNER JOIN TS_TIPO_ENTREGA te ON v.tipoEntregaID = te.tenID
        INNER JOIN TS_ESTADO_VENTA ev ON v.estadoVentaID = ev.esvID
        WHERE v.usuarioID = %s
        ORDER BY v.venID DESC
    """

    cursor.execute(query, (usuario_id,))
    historial = cursor.fetchall()

    cursor.close()
    connection.close()

    return historial

def obtener_promociones():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT 
            pr.promID,
            pr.promNombre,
            pr.promDescripcion,
            pr.promPorcentaje,
            pr.promFechaInicio,
            pr.promFechaFin,
            pr.estadoPromocionID,
            ep.esprEstado,
            p.proNombre
        FROM TP_PROMOCION pr
        INNER JOIN TP_PRODUCTO p ON pr.productoID = p.proID
        INNER JOIN TS_ESTADO_PROMOCION ep ON pr.estadoPromocionID = ep.esprID
        ORDER BY pr.promID DESC
    """

    cursor.execute(query)
    data = cursor.fetchall()

    cursor.close()
    connection.close()
    return data


def obtener_productos_para_promocion():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT proID, proNombre
        FROM TP_PRODUCTO
        WHERE estadoProductoID = 1
        ORDER BY proNombre ASC
    """

    cursor.execute(query)
    productos = cursor.fetchall()

    cursor.close()
    connection.close()

    return productos


def insertar_promocion(producto_id, nombre, porcentaje, fecha_inicio, fecha_fin, descripcion=None):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        if descripcion:
            query = """
                INSERT INTO TP_PROMOCION (
                    productoID,
                    estadoPromocionID,
                    promNombre,
                    promDescripcion,
                    promPorcentaje,
                    promFechaInicio,
                    promFechaFin
                )
                VALUES (%s, 1, %s, %s, %s, %s, %s)
            """
            valores = (
                producto_id,
                nombre,
                descripcion,
                porcentaje,
                fecha_inicio,
                fecha_fin
            )
        else:
            query = """
                INSERT INTO TP_PROMOCION (
                    productoID,
                    estadoPromocionID,
                    promNombre,
                    promPorcentaje,
                    promFechaInicio,
                    promFechaFin
                )
                VALUES (%s, 1, %s, %s, %s, %s)
            """
            valores = (
                producto_id,
                nombre,
                porcentaje,
                fecha_inicio,
                fecha_fin
            )

        cursor.execute(query, valores)
        connection.commit()
        return True

    except Exception as e:
        print("ERROR PROMOCION:", e)
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()

def cambiar_estado_promocion(promocion_id, nuevo_estado):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TP_PROMOCION
        SET estadoPromocionID = %s
        WHERE promID = %s
    """

    try:
        cursor.execute(query, (nuevo_estado, promocion_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al cambiar estado de promoción: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def eliminar_promocion(promocion_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = "DELETE FROM TP_PROMOCION WHERE promID = %s"

    try:
        cursor.execute(query, (promocion_id,))
        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error al eliminar promoción: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()

def obtener_categorias_admin():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT catID, catNombre
        FROM TS_CATEGORIA
        ORDER BY catNombre ASC
    """

    cursor.execute(query)
    categorias = cursor.fetchall()

    cursor.close()
    connection.close()

    return categorias


def obtener_lotes_producto(producto_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            lotID,
            lotCantidadInicial,
            lotCantidadDisponible,
            lotPrecioCompra,
            lotFechaIngreso,
            lotFechaVencimiento
        FROM TS_LOTE
        WHERE productoID = %s
        ORDER BY lotID DESC
    """

    cursor.execute(query, (producto_id,))
    lotes = cursor.fetchall()

    cursor.close()
    connection.close()

    return lotes


def obtener_stock_total_producto(producto_id):
    connection = get_connection()
    if not connection:
        return 0

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT IFNULL(SUM(lotCantidadDisponible), 0) AS stockTotal
        FROM TS_LOTE
        WHERE productoID = %s
    """

    cursor.execute(query, (producto_id,))
    data = cursor.fetchone()

    cursor.close()
    connection.close()

    return data["stockTotal"] if data else 0


def insertar_lote_producto(producto_id, cantidad, precio_compra, fecha_vencimiento=None):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        INSERT INTO TS_LOTE (
            productoID,
            lotCantidadInicial,
            lotCantidadDisponible,
            lotPrecioCompra,
            lotFechaVencimiento
        )
        VALUES (%s, %s, %s, %s, %s)
    """

    try:
        cursor.execute(
            query,
            (
                producto_id,
                cantidad,
                cantidad,
                precio_compra,
                fecha_vencimiento if fecha_vencimiento else None
            )
        )
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al insertar lote: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def insertar_categoria(nombre):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        cursor.execute(
            "INSERT INTO TS_CATEGORIA (catNombre) VALUES (%s)",
            (nombre,)
        )
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al crear categoría: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def actualizar_categoria(cat_id, nombre):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        cursor.execute(
            "UPDATE TS_CATEGORIA SET catNombre = %s WHERE catID = %s",
            (nombre, cat_id)
        )
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar categoría: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def eliminar_categoria(cat_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT COUNT(*) AS total FROM TP_PRODUCTO WHERE categoriaID = %s",
            (cat_id,)
        )
        data = cursor.fetchone()

        if data and int(data["total"]) > 0:
            return False

        cursor.execute("DELETE FROM TS_CATEGORIA WHERE catID = %s", (cat_id,))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar categoría: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()