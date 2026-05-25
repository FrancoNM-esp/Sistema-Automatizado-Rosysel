from flask import Blueprint
from app.controllers.product_controller import listar_productos, ver_detalle_producto

product_bp = Blueprint("product", __name__, url_prefix="/productos")


@product_bp.route("/")
def lista_productos():
    return listar_productos()


@product_bp.route("/<int:producto_id>")
def detalle_producto(producto_id):
    return ver_detalle_producto(producto_id)