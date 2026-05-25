from flask import Blueprint
from app.controllers.cart_controller import (
    agregar_al_carrito,
    ver_carrito as mostrar_carrito,
    quitar_del_carrito,
    aumentar_cantidad_producto,
    disminuir_cantidad_producto
)
from app.utils.decorators import login_required

cart_bp = Blueprint("cart", __name__, url_prefix="/carrito")


@cart_bp.route("/")
@login_required
def ver_carrito():
    return mostrar_carrito()


@cart_bp.route("/agregar/<int:producto_id>", methods=["POST"])
@login_required
def agregar_producto(producto_id):
    return agregar_al_carrito(producto_id)


@cart_bp.route("/eliminar/<int:dec_id>", methods=["POST"])
@login_required
def eliminar_producto(dec_id):
    return quitar_del_carrito(dec_id)


@cart_bp.route("/sumar/<int:dec_id>", methods=["POST"])
@login_required
def sumar_producto(dec_id):
    return aumentar_cantidad_producto(dec_id)


@cart_bp.route("/restar/<int:dec_id>", methods=["POST"])
@login_required
def restar_producto(dec_id):
    return disminuir_cantidad_producto(dec_id)