from flask import Blueprint
from app.controllers.receipt_controller import (
    vista_tipo_comprobante,
    procesar_tipo_comprobante,
    generar_boleta,
    generar_factura,
    descargar_boleta_pdf,
    descargar_factura_pdf
)
from app.utils.decorators import login_required

receipt_bp = Blueprint("receipt", __name__, url_prefix="/comprobante")


@receipt_bp.route("/<int:venta_id>")
@login_required
def tipo_comprobante(venta_id):
    return vista_tipo_comprobante(venta_id)


@receipt_bp.route("/procesar", methods=["POST"])
@login_required
def procesar():
    return procesar_tipo_comprobante()


@receipt_bp.route("/boleta/<int:venta_id>")
@login_required
def boleta(venta_id):
    return generar_boleta(venta_id)


@receipt_bp.route("/factura/<int:venta_id>")
@login_required
def factura(venta_id):
    return generar_factura(venta_id)


@receipt_bp.route("/boleta/<int:venta_id>/pdf")
@login_required
def boleta_pdf(venta_id):
    return descargar_boleta_pdf(venta_id)


@receipt_bp.route("/factura/<int:venta_id>/pdf")
@login_required
def factura_pdf(venta_id):
    return descargar_factura_pdf(venta_id)