from database.connection import get_connection


def obtener_telefonos_usuario(usuario_id):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            telID,
            telTipoTelefono,
            telTelefono,
            telPrincipal
        FROM TS_TELEFONO
        WHERE usuarioID = %s
        ORDER BY telPrincipal DESC, telID DESC
    """

    cursor.execute(query, (usuario_id,))
    telefonos = cursor.fetchall()

    cursor.close()
    connection.close()

    return telefonos


def agregar_telefono_usuario(usuario_id, tipo_telefono, telefono, principal):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        if principal == 1:
            query_reset = """
                UPDATE TS_TELEFONO
                SET telPrincipal = 0
                WHERE usuarioID = %s
            """
            cursor.execute(query_reset, (usuario_id,))

        query_insert = """
            INSERT INTO TS_TELEFONO (
                telTipoTelefono,
                telTelefono,
                usuarioID,
                telPrincipal
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(query_insert, (tipo_telefono, telefono, usuario_id, principal))
        connection.commit()
        return True

    except Exception as e:
        print(f"Error al agregar teléfono: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()


def eliminar_telefono_usuario(tel_id, usuario_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        DELETE FROM TS_TELEFONO
        WHERE telID = %s AND usuarioID = %s
    """

    try:
        cursor.execute(query, (tel_id, usuario_id))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar teléfono: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()

def marcar_telefono_principal(tel_id, usuario_id):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        query_reset = """
            UPDATE TS_TELEFONO
            SET telPrincipal = 0
            WHERE usuarioID = %s
        """
        cursor.execute(query_reset, (usuario_id,))

        query_principal = """
            UPDATE TS_TELEFONO
            SET telPrincipal = 1
            WHERE telID = %s AND usuarioID = %s
        """
        cursor.execute(query_principal, (tel_id, usuario_id))

        connection.commit()
        return True

    except Exception as e:
        print(f"Error al marcar teléfono principal: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()

def actualizar_telefono_usuario(tel_id, usuario_id, tipo_telefono, telefono, principal):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        if principal == 1:
            query_reset = """
                UPDATE TS_TELEFONO
                SET telPrincipal = 0
                WHERE usuarioID = %s
            """
            cursor.execute(query_reset, (usuario_id,))

        query_update = """
            UPDATE TS_TELEFONO
            SET telTipoTelefono = %s,
                telTelefono = %s,
                telPrincipal = %s
            WHERE telID = %s
              AND usuarioID = %s
        """

        cursor.execute(
            query_update,
            (tipo_telefono, telefono, principal, tel_id, usuario_id)
        )

        connection.commit()
        return True

    except Exception as e:
        print(f"Error al actualizar teléfono: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()

def obtener_telefono_principal_usuario(usuario_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT telID, telTelefono
        FROM TS_TELEFONO
        WHERE usuarioID = %s
        ORDER BY telPrincipal DESC, telID DESC
        LIMIT 1
    """

    cursor.execute(query, (usuario_id,))
    telefono = cursor.fetchone()

    cursor.close()
    connection.close()

    return telefono