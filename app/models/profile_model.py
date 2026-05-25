from database.connection import get_connection


def obtener_telefono_principal(usuario_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT telTelefono
        FROM TS_TELEFONO
        WHERE usuarioID = %s
        ORDER BY telPrincipal DESC
        LIMIT 1
    """

    cursor.execute(query, (usuario_id,))
    data = cursor.fetchone()

    cursor.close()
    connection.close()

    return data


def obtener_direccion_principal(usuario_id):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT dirDireccion
        FROM TS_DIRECCION
        WHERE usuarioID = %s
        ORDER BY dirPrincipal DESC
        LIMIT 1
    """

    cursor.execute(query, (usuario_id,))
    data = cursor.fetchone()

    cursor.close()
    connection.close()

    return data