from database.connection import get_connection


def registrar_auditoria(usuario_id, usuario, rol, accion, modulo, descripcion, ip):
    connection = get_connection()
    if not connection:
        print("Auditoría: sin conexión a BD.")
        return

    cursor = connection.cursor()
    try:
        query = """
            INSERT INTO TS_AUDITORIA_SISTEMA
                (usuarioID, audUsuario, audRol, audAccion, audModulo, audDescripcion, audIP)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (usuario_id, usuario, rol, accion, modulo, descripcion, ip))
        connection.commit()
    except Exception as e:
        print(f"Error al registrar auditoría: {e}")
    finally:
        cursor.close()
        connection.close()


def obtener_auditorias_admin(usuario=None, modulo=None, accion=None, ip=None):
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)
    try:
        conditions = []
        params = []

        if usuario:
            conditions.append("audUsuario LIKE %s")
            params.append(f"%{usuario}%")
        if modulo:
            conditions.append("audModulo LIKE %s")
            params.append(f"%{modulo}%")
        if accion:
            conditions.append("audAccion LIKE %s")
            params.append(f"%{accion}%")
        if ip:
            conditions.append("audIP LIKE %s")
            params.append(f"%{ip}%")

        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

        query = f"""
            SELECT audID, audFecha, audUsuario, audRol, audModulo,
                   audAccion, audDescripcion, audIP
            FROM TS_AUDITORIA_SISTEMA
            {where}
            ORDER BY audFecha DESC
            LIMIT 500
        """

        cursor.execute(query, tuple(params))
        return cursor.fetchall()
    except Exception as e:
        print(f"Error al obtener auditorías: {e}")
        return []
    finally:
        cursor.close()
        connection.close()
