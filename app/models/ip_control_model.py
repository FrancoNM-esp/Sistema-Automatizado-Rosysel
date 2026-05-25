from database.connection import get_connection
from datetime import datetime, timedelta
import platform


MAX_INTENTOS = 5
MINUTOS_BLOQUEO = 1


def generar_comando_bloqueo(ip):
    sistema = platform.system()

    if sistema == "Windows":
        comando = f'netsh advfirewall firewall add rule name="Bloqueo Rosysel {ip}" dir=in action=block remoteip={ip}'
    elif sistema == "Linux":
        comando = f"sudo ufw deny from {ip}"
    else:
        comando = f"Bloqueo manual requerido para IP {ip}"

    return sistema, comando


def obtener_ip_control(ip):
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM TS_IP_CONTROL
        WHERE ipDireccion = %s
        LIMIT 1
    """

    cursor.execute(query, (ip,))
    data = cursor.fetchone()

    cursor.close()
    connection.close()

    return data


def desbloquear_ip_temporal(ip):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TS_IP_CONTROL
        SET ipIntentos = 0,
            ipBloqueado = 0,
            ipTiempoBloqueo = NULL
        WHERE ipDireccion = %s
    """

    try:
        cursor.execute(query, (ip,))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al desbloquear IP: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()


def ip_esta_bloqueada(ip):
    data = obtener_ip_control(ip)

    if not data:
        return False

    if int(data["ipBloqueado"]) != 1:
        return False

    tiempo_bloqueo = data.get("ipTiempoBloqueo")

    # Si por algún motivo quedó bloqueada sin tiempo, la liberamos
    if not tiempo_bloqueo:
        desbloquear_ip_temporal(ip)
        return False

    # Si ya pasó el tiempo de bloqueo, se desbloquea automáticamente
    if datetime.now() >= tiempo_bloqueo:
        desbloquear_ip_temporal(ip)
        return False

    return True


def registrar_intento_fallido_ip(ip):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM TS_IP_CONTROL WHERE ipDireccion = %s LIMIT 1",
            (ip,)
        )
        data = cursor.fetchone()

        ahora = datetime.now()

        if not data:
            query_insert = """
                INSERT INTO TS_IP_CONTROL (
                    ipDireccion,
                    ipIntentos,
                    ipBloqueado,
                    ipUltimoIntento
                )
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query_insert, (ip, 1, 0, ahora))
        else:
            nuevos_intentos = int(data["ipIntentos"]) + 1

            bloqueado = 1 if nuevos_intentos >= MAX_INTENTOS else 0
            tiempo_bloqueo = ahora + timedelta(minutes=MINUTOS_BLOQUEO) if bloqueado else None
            sistema, comando = generar_comando_bloqueo(ip) if bloqueado else (None, None)

            query_update = """
                UPDATE TS_IP_CONTROL
                SET
                    ipIntentos = %s,
                    ipBloqueado = %s,
                    ipSistemaOperativo = COALESCE(%s, ipSistemaOperativo),
                    ipComandoBloqueo = COALESCE(%s, ipComandoBloqueo),
                    ipUltimoIntento = %s,
                    ipTiempoBloqueo = %s
                WHERE ipDireccion = %s
            """

            cursor.execute(
                query_update,
                (
                    nuevos_intentos,
                    bloqueado,
                    sistema,
                    comando,
                    ahora,
                    tiempo_bloqueo,
                    ip
                )
            )

        connection.commit()
        return True

    except Exception as e:
        print(f"Error IP control: {e}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()


def limpiar_intentos_ip(ip):
    connection = get_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    query = """
        UPDATE TS_IP_CONTROL
        SET ipIntentos = 0,
            ipTiempoBloqueo = NULL
        WHERE ipDireccion = %s
          AND ipBloqueado = 0
    """

    try:
        cursor.execute(query, (ip,))
        connection.commit()
        return True
    except Exception as e:
        print(f"Error al limpiar intentos IP: {e}")
        connection.rollback()
        return False
    finally:
        cursor.close()
        connection.close()