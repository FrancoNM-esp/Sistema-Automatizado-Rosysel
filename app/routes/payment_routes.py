from flask import Blueprint, request
from app.controllers.payment_controller import vista_pago, procesar_pago
from app.utils.decorators import login_required

payment_bp = Blueprint("payment", __name__, url_prefix="/pago")


@payment_bp.route("/<int:venta_id>")
@login_required
def pagar(venta_id):
    return vista_pago(venta_id)


@payment_bp.route("/procesar", methods=["POST"])
@login_required
def procesar():
    return procesar_pago()