from flask import Blueprint
from app.controllers.seller_controller import (
    ver_dashboard_vendedor,
    ver_detalle_venta_vendedor,
    guardar_actualizacion_venta
)
from app.utils.decorators import roles_required

seller_bp = Blueprint("seller", __name__, url_prefix="/seller")


@seller_bp.route("/dashboard")
@roles_required("Vendedor", "Administrador")
def dashboard():
    return ver_dashboard_vendedor()


@seller_bp.route("/venta/<int:venta_id>")
@roles_required("Vendedor", "Administrador")
def detalle_venta(venta_id):
    return ver_detalle_venta_vendedor(venta_id)


@seller_bp.route("/venta/<int:venta_id>/actualizar", methods=["POST"])
@roles_required("Vendedor", "Administrador")
def actualizar_venta(venta_id):
    return guardar_actualizacion_venta(venta_id)