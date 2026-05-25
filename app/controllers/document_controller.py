from flask import request, jsonify
from app.services.document_service import consultar_documento


def consultar_documento_api():
    data = request.get_json()

    if not data:
        return jsonify({
            "ok": False,
            "mensaje": "No se recibió información."
        }), 400

    tipo = data.get("tipo", "").strip().lower()
    numero = data.get("numero", "").strip()

    resultado = consultar_documento(tipo, numero)

    if not resultado["ok"]:
        return jsonify(resultado), 400

    return jsonify(resultado), 200