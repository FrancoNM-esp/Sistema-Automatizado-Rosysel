import mercadopago
from flask import current_app


def crear_preferencia_mercadopago(venta_id, total):
    sdk = mercadopago.SDK(current_app.config["MP_ACCESS_TOKEN"])

    preference_data = {
        "items": [
            {
                "title": f"Compra Rosysel #{venta_id}",
                "quantity": 1,
                "unit_price": float(total)
            }
        ],
        "back_urls": {
            "success": current_app.config["MP_BACK_URL_SUCCESS"],
            "failure": current_app.config["MP_BACK_URL_FAILURE"],
            "pending": current_app.config["MP_BACK_URL_PENDING"]
        },
        "auto_return": "approved",
        "external_reference": str(venta_id)
    }

    try:
        preference_response = sdk.preference().create(preference_data)
        print("Respuesta Mercado Pago:", preference_response)

        response_data = preference_response.get("response", {})
        preference_id = response_data.get("id")

        if not preference_id:
            print("Error Mercado Pago:", response_data)
            return None

        return preference_id

    except Exception as e:
        print("Excepción Mercado Pago:", e)
        return None