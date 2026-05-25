from flask import Blueprint
from app.controllers.profile_controller import (
    ver_perfil,
    ver_editar_perfil,
    guardar_editar_perfil,
    ver_telefonos,
    guardar_telefono,
    quitar_telefono,
    ver_direcciones,
    guardar_direccion,
    quitar_direccion,
    ver_pedidos,
    ver_detalle_pedido,
    hacer_telefono_principal,
    hacer_direccion_principal,
    editar_telefono,
    editar_direccion
)
from app.utils.decorators import login_required

profile_bp = Blueprint("profile", __name__, url_prefix="/perfil")


@profile_bp.route("/")
@login_required
def perfil():
    return ver_perfil()


@profile_bp.route("/editar")
@login_required
def editar_perfil():
    return ver_editar_perfil()


@profile_bp.route("/editar/guardar", methods=["POST"])
@login_required
def guardar_edicion_perfil():
    return guardar_editar_perfil()


@profile_bp.route("/telefonos")
@login_required
def telefonos():
    return ver_telefonos()


@profile_bp.route("/telefonos/agregar", methods=["POST"])
@login_required
def agregar_telefono():
    return guardar_telefono()


@profile_bp.route("/telefonos/eliminar/<int:tel_id>", methods=["POST"])
@login_required
def eliminar_telefono(tel_id):
    return quitar_telefono(tel_id)


@profile_bp.route("/direcciones")
@login_required
def direcciones():
    return ver_direcciones()


@profile_bp.route("/direcciones/agregar", methods=["POST"])
@login_required
def agregar_direccion():
    return guardar_direccion()


@profile_bp.route("/direcciones/eliminar/<int:dir_id>", methods=["POST"])
@login_required
def eliminar_direccion(dir_id):
    return quitar_direccion(dir_id)

@profile_bp.route("/pedidos")
@login_required
def pedidos():
    return ver_pedidos()


@profile_bp.route("/pedidos/<int:venta_id>")
@login_required
def detalle_pedido(venta_id):
    return ver_detalle_pedido(venta_id)

@profile_bp.route("/telefonos/principal/<int:tel_id>", methods=["POST"])
@login_required
def telefono_principal(tel_id):
    return hacer_telefono_principal(tel_id)


@profile_bp.route("/direcciones/principal/<int:dir_id>", methods=["POST"])
@login_required
def direccion_principal(dir_id):
    return hacer_direccion_principal(dir_id)

@profile_bp.route("/telefonos/editar/<int:tel_id>", methods=["POST"])
@login_required
def actualizar_telefono(tel_id):
    return editar_telefono(tel_id)


@profile_bp.route("/direcciones/editar/<int:dir_id>", methods=["POST"])
@login_required
def actualizar_direccion(dir_id):
    return editar_direccion(dir_id)