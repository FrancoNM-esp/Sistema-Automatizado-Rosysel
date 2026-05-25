from flask import Blueprint
from app.controllers.favorite_controller import (
    agregar_a_favoritos,
    ver_favoritos as mostrar_favoritos,
    quitar_de_favoritos
)
from app.utils.decorators import login_required

favorite_bp = Blueprint("favorite", __name__, url_prefix="/favoritos")


@favorite_bp.route("/")
@login_required
def ver_favoritos():
    return mostrar_favoritos()


@favorite_bp.route("/agregar/<int:producto_id>", methods=["POST"])
@login_required
def agregar_producto(producto_id):
    return agregar_a_favoritos(producto_id)


@favorite_bp.route("/eliminar/<int:fav_id>", methods=["POST"])
@login_required
def eliminar_producto(fav_id):
    return quitar_de_favoritos(fav_id)