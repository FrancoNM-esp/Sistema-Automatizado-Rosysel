import requests
from config import Config


def consultar_documento(tipo, numero):
    numero = str(numero).strip()

    if tipo == "dni":
        if len(numero) != 8 or not numero.isdigit():
            return {"ok": False, "mensaje": "El DNI debe tener 8 dígitos."}

        url = f"{Config.APISPERU_DNI_URL}{numero}?token={Config.APISPERU_TOKEN}"

    elif tipo == "ruc":
        if len(numero) != 11 or not numero.isdigit():
            return {"ok": False, "mensaje": "El RUC debe tener 11 dígitos."}

        url = f"{Config.APISPERU_RUC_URL}{numero}?token={Config.APISPERU_TOKEN}"

    else:
        return {"ok": False, "mensaje": "Tipo de documento no válido."}

    try:
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            return {
                "ok": False,
                "mensaje": f"Error al consultar API externa. Código HTTP: {response.status_code}"
            }

        data = response.json()

        return {
            "ok": True,
            "data": data
        }

    except requests.exceptions.RequestException as e:
        return {
            "ok": False,
            "mensaje": f"No se pudo conectar con APISPERU: {str(e)}"
        }