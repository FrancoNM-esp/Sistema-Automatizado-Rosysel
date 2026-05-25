from flask import Blueprint
from app.controllers.document_controller import consultar_documento_api

document_bp = Blueprint("document", __name__, url_prefix="/api/documento")


@document_bp.route("/consultar", methods=["POST"])
def consultar_documento_route():
    return consultar_documento_api()