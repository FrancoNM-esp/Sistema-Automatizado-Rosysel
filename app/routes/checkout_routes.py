from flask import Blueprint, request
from app.controllers.checkout_controller import (
    resumen_compra,
    confirmar_compra,
    compra_exitosa
)
from app.utils.decorators import login_required

checkout_bp = Blueprint("checkout", __name__, url_prefix="/checkout")


@checkout_bp.route("/", methods=["GET"])
@login_required
def resumen():
    return resumen_compra()


@checkout_bp.route("/confirmar", methods=["POST"])
@login_required
def confirmar():
    return confirmar_compra()


@checkout_bp.route("/exito/<int:venta_id>")
@login_required
def exito(venta_id):
    return compra_exitosa(venta_id)