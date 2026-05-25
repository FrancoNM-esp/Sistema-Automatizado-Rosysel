from database.connection import get_connection


def buscar_usuario_por_username(username):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)
    query = "SELECT * FROM TP_USUARIO WHERE usuUserName = %s"
    cursor.execute(query, (username,))
    usuario = cursor.fetchone()

    cursor.close()
    connection.close()
    return usuario


def buscar_usuario_por_correo(correo):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)
    query = "SELECT * FROM TP_USUARIO WHERE usuCorreo = %s"
    cursor.execute(query, (correo,))
    usuario = cursor.fetchone()

    cursor.close()
    connection.close()
    return usuario


def buscar_usuario_por_dni(dni):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)
    query = "SELECT * FROM TP_USUARIO WHERE usuDNI = %s"
    cursor.execute(query, (dni,))
    usuario = cursor.fetchone()

    cursor.close()
    connection.close()
    return usuario


def crear_usuario(data):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    genero_texto = str(data["genero"]).strip().lower()

    mapa_genero = {
        "masculino": 1,
        "femenino": 2,
        "otro": 3
    }

    genero_id = mapa_genero.get(genero_texto)

    if not genero_id:
        print("Error al crear usuario: género no válido.")
        cursor.close()
        connection.close()
        return False

    query = """
        INSERT INTO TP_USUARIO (
            usuUserName,
            usuApellidoPaterno,
            usuApellidoMaterno,
            usuNombres,
            usuFechaNacimiento,
            generoID,
            usuDNI,
            usuCorreo,
            usuContrasena,
            rolesID,
            estadoUsuarioID
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 3, 1)
    """

    values = (
        data["username"],
        data["apellido_paterno"],
        data["apellido_materno"],
        data["nombres"],
        data["fecha_nacimiento"],
        genero_id,
        data["dni"],
        data["correo"],
        data["password"]
    )

    try:
        cursor.execute(query, values)
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al crear usuario: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def buscar_usuario_por_username_o_correo(usuario_o_correo):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)
    query = """
        SELECT 
            u.*,
            r.rolNombre,
            eu.esuEstado
        FROM TP_USUARIO u
        INNER JOIN TS_ROLES r ON u.rolesID = r.rolID
        INNER JOIN TS_ESTADO_USUARIO eu ON u.estadoUsuarioID = eu.esuID
        WHERE u.usuUserName = %s OR u.usuCorreo = %s
        LIMIT 1
    """
    cursor.execute(query, (usuario_o_correo, usuario_o_correo))
    usuario = cursor.fetchone()

    cursor.close()
    connection.close()
    return usuario


# ================================
# COMPRAS DEL USUARIO (PERFIL)
# ================================

def obtener_compras_usuario(usuario_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT 
            v.venID,
            v.venTotal,
            v.venFechaRegistro,
            tc.tcoNombre AS tipoComprobante,
            c.comNumero,
            te.tenNombre AS tipoEntrega,
            ee.eseEstado AS estadoEnvio,
            ev.envCodigoRastreo,
            ev.envCodigoRecojo,
            ev.envMensajeVendedor,
            ev.envImagenEvidencia
        FROM TP_VENTA v
        LEFT JOIN TP_COMPROBANTE c ON v.venID = c.ventaID
        LEFT JOIN TS_TIPO_COMPROBANTE tc ON c.tipoComprobanteID = tc.tcoID
        LEFT JOIN TS_TIPO_ENTREGA te ON v.tipoEntregaID = te.tenID
        LEFT JOIN TP_ENTREGA_VENTA ev ON v.venID = ev.ventaID
        LEFT JOIN TS_ESTADO_ENVIO ee ON ev.estadoEnvioID = ee.eseID
        WHERE v.usuarioID = %s
        ORDER BY v.venID DESC
    """

    cursor.execute(query, (usuario_id,))
    compras = cursor.fetchall()

    cursor.close()
    connection.close()

    return compras


def obtener_detalle_compra(venta_id):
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
    """

    cursor.execute(query, (venta_id,))
    detalles = cursor.fetchall()

    cursor.close()
    connection.close()

    return detalles

def obtener_usuario_por_id(usuario_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            usuID,
            usuUserName,
            usuApellidoPaterno,
            usuApellidoMaterno,
            usuNombres,
            usuFechaNacimiento,
            generoID,
            usuDNI,
            usuCorreo
        FROM TP_USUARIO
        WHERE usuID = %s
        LIMIT 1
    """

    cursor.execute(query, (usuario_id,))
    usuario = cursor.fetchone()

    cursor.close()
    connection.close()

    return usuario


def actualizar_usuario_perfil(usuario_id, nombres, apellido_paterno, apellido_materno, correo):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TP_USUARIO
        SET
            usuNombres = %s,
            usuApellidoPaterno = %s,
            usuApellidoMaterno = %s,
            usuCorreo = %s
        WHERE usuID = %s
    """

    try:
        cursor.execute(query, (nombres, apellido_paterno, apellido_materno, correo, usuario_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar perfil: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def correo_pertenece_a_otro_usuario(correo, usuario_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT usuID
        FROM TP_USUARIO
        WHERE usuCorreo = %s AND usuID <> %s
        LIMIT 1
    """

    cursor.execute(query, (correo, usuario_id))
    usuario = cursor.fetchone()

    cursor.close()
    connection.close()

    return usuario