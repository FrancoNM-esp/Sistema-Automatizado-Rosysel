from database.connection import get_connection


def obtener_direcciones_usuario(usuario_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            d.dirID,
            d.dirTipoDireccion,
            d.dirDireccion,
            d.dirReferencia,
            d.dirPrincipal,
            dis.disNombre AS distrito,
            p.proNombre AS provincia,
            dep.depNombre AS departamento
        FROM TS_DIRECCION d
        INNER JOIN TT_DISTRITO dis ON d.distritoID = dis.disID
        INNER JOIN TT_PROVINCIA p ON dis.provinciaID = p.proID
        INNER JOIN TT_DEPARTAMENTO dep ON p.departamentoID = dep.depID
        WHERE d.usuarioID = %s
        ORDER BY d.dirPrincipal DESC, d.dirID DESC
    """

    cursor.execute(query, (usuario_id,))
    direcciones = cursor.fetchall()

    cursor.close()
    connection.close()

    return direcciones


def obtener_distritos():
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            dis.disID,
            dis.disNombre,
            p.proNombre AS provincia,
            dep.depNombre AS departamento
        FROM TT_DISTRITO dis
        INNER JOIN TT_PROVINCIA p ON dis.provinciaID = p.proID
        INNER JOIN TT_DEPARTAMENTO dep ON p.departamentoID = dep.depID
        ORDER BY dep.depNombre, p.proNombre, dis.disNombre
    """

    cursor.execute(query)
    distritos = cursor.fetchall()

    cursor.close()
    connection.close()

    return distritos


def agregar_direccion_usuario(usuario_id, distrito_id, tipo_direccion, direccion, referencia, principal):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        if principal == 1:
            query_reset = """
                UPDATE TS_DIRECCION
                SET dirPrincipal = 0
                WHERE usuarioID = %s
            """
            cursor.execute(query_reset, (usuario_id,))

        query_insert = """
            INSERT INTO TS_DIRECCION (
                usuarioID,
                distritoID,
                dirTipoDireccion,
                dirDireccion,
                dirReferencia,
                dirPrincipal
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            query_insert,
            (usuario_id, distrito_id, tipo_direccion, direccion, referencia, principal)
        )
        connection.commit()
        return True

    except Exception as e:
        print(f"Error al agregar dirección: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()


def eliminar_direccion_usuario(dir_id, usuario_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        DELETE FROM TS_DIRECCION
        WHERE dirID = %s AND usuarioID = %s
    """

    try:
        cursor.execute(query, (dir_id, usuario_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar dirección: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()

def marcar_direccion_principal(dir_id, usuario_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        query_reset = """
            UPDATE TS_DIRECCION
            SET dirPrincipal = 0
            WHERE usuarioID = %s
        """
        cursor.execute(query_reset, (usuario_id,))

        query_principal = """
            UPDATE TS_DIRECCION
            SET dirPrincipal = 1
            WHERE dirID = %s AND usuarioID = %s
        """
        cursor.execute(query_principal, (dir_id, usuario_id))

        connection.commit()
        return True

    except Exception as e:
        print(f"Error al marcar dirección principal: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()

def actualizar_direccion_usuario(
    dir_id,
    usuario_id,
    distrito_id,
    tipo_direccion,
    direccion,
    referencia,
    principal
):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        if principal == 1:
            query_reset = """
                UPDATE TS_DIRECCION
                SET dirPrincipal = 0
                WHERE usuarioID = %s
            """
            cursor.execute(query_reset, (usuario_id,))

        query_update = """
            UPDATE TS_DIRECCION
            SET distritoID = %s,
                dirTipoDireccion = %s,
                dirDireccion = %s,
                dirReferencia = %s,
                dirPrincipal = %s
            WHERE dirID = %s
              AND usuarioID = %s
        """

        cursor.execute(
            query_update,
            (
                distrito_id,
                tipo_direccion,
                direccion,
                referencia,
                principal,
                dir_id,
                usuario_id
            )
        )

        connection.commit()
        return True

    except Exception as e:
        print(f"Error al actualizar dirección: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()

def obtener_direccion_principal_usuario(usuario_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            d.dirID,
            d.dirDireccion,
            d.dirReferencia,
            dis.disID,
            p.proID,
            dep.depID
        FROM TS_DIRECCION d
        INNER JOIN TT_DISTRITO dis ON d.distritoID = dis.disID
        INNER JOIN TT_PROVINCIA p ON dis.provinciaID = p.proID
        INNER JOIN TT_DEPARTAMENTO dep ON p.departamentoID = dep.depID
        WHERE d.usuarioID = %s
        ORDER BY d.dirPrincipal DESC, d.dirID DESC
        LIMIT 1
    """

    cursor.execute(query, (usuario_id,))
    direccion = cursor.fetchone()

    cursor.close()
    connection.close()

    return direccion