from app.models.phone_model import obtener_telefono_principal_usuario
from app.models.address_model import obtener_direccion_principal_usuario
from database.connection import get_connection


def crear_venta_base_desde_carrito(usuario_id, tipo_entrega_id, subtotal, costo_delivery, total):
    connection = get_connection()
    if not connection:
        return {"ok": False, "mensaje": "No se pudo conectar con la base de datos."}

    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        query_carrito = """
            SELECT carID
            FROM TP_CARRITO
            WHERE usuarioID = %s AND estadoCarritoID = 1
            LIMIT 1
        """
        cursor.execute(query_carrito, (usuario_id,))
        carrito = cursor.fetchone()

        if not carrito:
            connection.rollback()
            return {"ok": False, "mensaje": "No se encontró un carrito activo."}

        query_items = """
            SELECT COUNT(*) AS totalItems
            FROM TP_DETALLE_CARRITO
            WHERE carritoID = %s
        """
        cursor.execute(query_items, (carrito["carID"],))
        items = cursor.fetchone()

        if not items or int(items["totalItems"]) == 0:
            connection.rollback()
            return {"ok": False, "mensaje": "El carrito está vacío."}

        # Buscar venta pendiente incompleta del mismo usuario
        query_venta_existente = """
            SELECT v.venID
            FROM TP_VENTA v
            LEFT JOIN TP_PAGO p ON v.venID = p.ventaID
            LEFT JOIN TP_DETALLE_VENTA dv ON v.venID = dv.ventaID
            WHERE v.usuarioID = %s
              AND v.estadoVentaID = 1
              AND p.pagID IS NULL
              AND dv.devID IS NULL
            ORDER BY v.venID DESC
            LIMIT 1
            FOR UPDATE
        """
        cursor.execute(query_venta_existente, (usuario_id,))
        venta_existente = cursor.fetchone()

        if venta_existente:
            query_update = """
                UPDATE TP_VENTA
                SET tipoEntregaID = %s,
                    venSubtotal = %s,
                    venCostoDelivery = %s,
                    venTotal = %s
                WHERE venID = %s
            """
            cursor.execute(
                query_update,
                (
                    tipo_entrega_id,
                    subtotal,
                    costo_delivery,
                    total,
                    venta_existente["venID"]
                )
            )

            connection.commit()

            return {
                "ok": True,
                "venta_id": venta_existente["venID"],
                "carrito_id": carrito["carID"],
                "mensaje": "Venta pendiente reutilizada correctamente."
            }

        query_venta = """
            INSERT INTO TP_VENTA (
                usuarioID,
                estadoVentaID,
                tipoEntregaID,
                venSubtotal,
                venCostoDelivery,
                venTotal
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            query_venta,
            (usuario_id, 1, tipo_entrega_id, subtotal, costo_delivery, total)
        )

        venta_id = cursor.lastrowid

        connection.commit()

        return {
            "ok": True,
            "venta_id": venta_id,
            "carrito_id": carrito["carID"],
            "mensaje": "Venta base creada correctamente."
        }

    except Exception as e:
        connection.rollback()
        return {"ok": False, "mensaje": f"Error al crear la venta base: {e}"}

    finally:
        cursor.close()
        connection.close()


def finalizar_venta_desde_carrito(usuario_id, venta_id):
    connection = get_connection()
    if not connection:
        return {"ok": False, "mensaje": "No se pudo conectar con la base de datos."}

    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        query_carrito = """
            SELECT carID
            FROM TP_CARRITO
            WHERE usuarioID = %s AND estadoCarritoID = 1
            LIMIT 1
            FOR UPDATE
        """
        cursor.execute(query_carrito, (usuario_id,))
        carrito = cursor.fetchone()

        if not carrito:
            connection.rollback()
            return {"ok": False, "mensaje": "No se encontró un carrito activo para finalizar la venta."}

        carrito_id = carrito["carID"]

        query_items = """
            SELECT
                dc.productoID,
                dc.decCantidad,
                dc.decPrecioUnitario,
                dc.decSubtotal
            FROM TP_DETALLE_CARRITO dc
            WHERE dc.carritoID = %s
        """
        cursor.execute(query_items, (carrito_id,))
        items = cursor.fetchall()

        if not items:
            connection.rollback()
            return {"ok": False, "mensaje": "El carrito está vacío."}

        query_validar_detalle = """
            SELECT COUNT(*) AS total
            FROM TP_DETALLE_VENTA
            WHERE ventaID = %s
        """
        cursor.execute(query_validar_detalle, (venta_id,))
        detalle_existente = cursor.fetchone()

        if detalle_existente and int(detalle_existente["total"]) > 0:
            connection.rollback()
            return {"ok": False, "mensaje": "La venta ya fue finalizada anteriormente."}

        lotes_asignados = []

        for item in items:
            query_lote = """
                SELECT
                    lotID,
                    lotCantidadDisponible
                FROM TS_LOTE
                WHERE productoID = %s
                  AND lotCantidadDisponible >= %s
                ORDER BY lotFechaIngreso ASC, lotID ASC
                LIMIT 1
                FOR UPDATE
            """
            cursor.execute(query_lote, (item["productoID"], item["decCantidad"]))
            lote = cursor.fetchone()

            if not lote:
                connection.rollback()
                return {
                    "ok": False,
                    "mensaje": f"No hay stock suficiente por lote para el producto ID {item['productoID']}."
                }

            lotes_asignados.append({
                "productoID": item["productoID"],
                "cantidad": item["decCantidad"],
                "precio": item["decPrecioUnitario"],
                "subtotal": item["decSubtotal"],
                "loteID": lote["lotID"]
            })

        query_detalle = """
            INSERT INTO TP_DETALLE_VENTA (
                ventaID,
                productoID,
                loteID,
                devCantidad,
                devPrecioVenta,
                devSubtotal
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        query_update_lote = """
            UPDATE TS_LOTE
            SET lotCantidadDisponible = lotCantidadDisponible - %s
            WHERE lotID = %s
        """

        for item in lotes_asignados:
            cursor.execute(
                query_detalle,
                (
                    venta_id,
                    item["productoID"],
                    item["loteID"],
                    item["cantidad"],
                    item["precio"],
                    item["subtotal"]
                )
            )

            cursor.execute(
                query_update_lote,
                (item["cantidad"], item["loteID"])
            )

        query_cerrar_carrito = """
            UPDATE TP_CARRITO
            SET estadoCarritoID = 2
            WHERE carID = %s
        """
        cursor.execute(query_cerrar_carrito, (carrito_id,))

        query_actualizar_venta = """
            UPDATE TP_VENTA
            SET estadoVentaID = 2
            WHERE venID = %s
            AND usuarioID = %s
        """
        cursor.execute(query_actualizar_venta, (venta_id, usuario_id))

        telefono = obtener_telefono_principal_usuario(usuario_id)
        direccion = obtener_direccion_principal_usuario(usuario_id)

        query_usuario = """
            SELECT
                usuDNI,
                usuNombres,
                usuApellidoPaterno,
                usuApellidoMaterno
            FROM TP_USUARIO
            WHERE usuID = %s
            LIMIT 1
        """
        cursor.execute(query_usuario, (usuario_id,))
        usuario = cursor.fetchone()

        query_entrega = """
            INSERT INTO TP_ENTREGA_VENTA (
                ventaID,
                estadoEnvioID,
                direccionUsuarioID,
                envDniDestinatario,
                envNombresDestinatario,
                envApellidoPaternoDestinatario,
                envApellidoMaternoDestinatario,
                envTelefonoDestinatario,
                depID,
                proID,
                disID,
                envDireccion,
                envReferencia
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            query_entrega,
            (
                venta_id,
                1,
                direccion["dirID"] if direccion else None,
                usuario["usuDNI"] if usuario else None,
                usuario["usuNombres"] if usuario else None,
                usuario["usuApellidoPaterno"] if usuario else None,
                usuario["usuApellidoMaterno"] if usuario else None,
                telefono["telTelefono"] if telefono else None,
                direccion["depID"] if direccion else None,
                direccion["proID"] if direccion else None,
                direccion["disID"] if direccion else None,
                direccion["dirDireccion"] if direccion else None,
                direccion["dirReferencia"] if direccion else None
            )
        )

        connection.commit()

        return {
            "ok": True,
            "mensaje": "Venta finalizada correctamente."
        }

    except Exception as e:
        connection.rollback()
        return {"ok": False, "mensaje": f"Error al finalizar la venta: {e}"}

    finally:
        cursor.close()
        connection.close()

def obtener_detalle_completo_venta(venta_id):
    connection = get_connection()
    if not connection:
        return None, []

    cursor = connection.cursor(dictionary=True)

    query_venta = """
        SELECT 
            v.venID,
            v.venSubtotal,
            v.venCostoDelivery,
            v.venTotal,
            v.venFechaRegistro,
            u.usuNombres,
            u.usuApellidoPaterno,
            te.tenNombre AS tipoEntrega,
            ent.envTelefonoDestinatario,
            ent.envDireccion,
            ent.envReferencia
        FROM TP_VENTA v
        INNER JOIN TP_USUARIO u ON v.usuarioID = u.usuID
        INNER JOIN TS_TIPO_ENTREGA te ON v.tipoEntregaID = te.tenID
        LEFT JOIN TP_ENTREGA_VENTA ent ON v.venID = ent.ventaID
        WHERE v.venID = %s
        LIMIT 1
    """

    cursor.execute(query_venta, (venta_id,))
    venta = cursor.fetchone()

    query_items = """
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

    cursor.execute(query_items, (venta_id,))
    items = cursor.fetchall()

    cursor.close()
    connection.close()

    return venta, items