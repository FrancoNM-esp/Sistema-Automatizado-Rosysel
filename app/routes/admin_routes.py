from flask import Blueprint, render_template
from app.controllers.audit_controller import ver_auditoria_admin
from app.controllers.admin_controller import (
    dashboard_admin,
    ver_usuarios_admin,
    ver_ventas_admin,
    ver_productos_admin,
    crear_producto,
    mostrar_editar_producto,
    guardar_editar_producto,
    cambiar_estado_producto_admin,
    ver_detalle_venta_admin,
    cambiar_estado_venta_controller,
    cambiar_estado_pago_controller,
    cambiar_estado_envio_controller,
    cambiar_estado_usuario_admin,
    actualizar_delivery_admin_controller,
    ver_detalle_usuario_admin,
    ver_promociones_admin,
    crear_promocion_admin,
    cambiar_estado_promocion_admin,
    eliminar_promocion_admin,
    mostrar_nuevo_producto,
    agregar_lote_producto_admin,
    ver_categorias_admin,
    crear_categoria_admin,
    editar_categoria_admin,
    eliminar_categoria_admin,
    apariencia_admin
)
from app.utils.decorators import roles_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@roles_required("Administrador")
def dashboard():
    return dashboard_admin()


@admin_bp.route("/usuarios")
@roles_required("Administrador")
def usuarios():
    return ver_usuarios_admin()


@admin_bp.route("/ventas")
@roles_required("Administrador")
def ventas():
    return ver_ventas_admin()


@admin_bp.route("/productos")
@roles_required("Administrador")
def productos():
    return ver_productos_admin()


@admin_bp.route("/productos/nuevo")
@roles_required("Administrador")
def nuevo_producto():
    return mostrar_nuevo_producto()


@admin_bp.route("/productos/guardar", methods=["POST"])
@roles_required("Administrador")
def guardar_producto():
    return crear_producto()

@admin_bp.route("/productos/editar/<int:producto_id>")
@roles_required("Administrador")
def editar_producto(producto_id):
    return mostrar_editar_producto(producto_id)


@admin_bp.route("/productos/actualizar/<int:producto_id>", methods=["POST"])
@roles_required("Administrador")
def actualizar_producto(producto_id):
    return guardar_editar_producto(producto_id)

@admin_bp.route("/productos/estado/<int:producto_id>", methods=["POST"])
@roles_required("Administrador")
def cambiar_estado_producto_route(producto_id):
    return cambiar_estado_producto_admin(producto_id)

@admin_bp.route("/ventas/<int:venta_id>")
@roles_required("Administrador")
def detalle_venta(venta_id):
    return ver_detalle_venta_admin(venta_id)

@admin_bp.route("/ventas/<int:venta_id>/estado-venta", methods=["POST"])
@roles_required("Administrador")
def cambiar_estado_venta(venta_id):
    return cambiar_estado_venta_controller(venta_id)


@admin_bp.route("/ventas/<int:venta_id>/estado-pago", methods=["POST"])
@roles_required("Administrador")
def cambiar_estado_pago(venta_id):
    return cambiar_estado_pago_controller(venta_id)


@admin_bp.route("/ventas/<int:venta_id>/estado-envio", methods=["POST"])
@roles_required("Administrador")
def cambiar_estado_envio(venta_id):
    return cambiar_estado_envio_controller(venta_id)

@admin_bp.route("/usuarios/estado/<int:usuario_id>", methods=["POST"])
@roles_required("Administrador")
def cambiar_estado_usuario_route(usuario_id):
    return cambiar_estado_usuario_admin(usuario_id)

@admin_bp.route("/ventas/<int:venta_id>/delivery", methods=["POST"])
@roles_required("Administrador")
def actualizar_delivery_admin(venta_id):
    return actualizar_delivery_admin_controller(venta_id)

@admin_bp.route("/usuarios/<int:usuario_id>")
@roles_required("Administrador")
def detalle_usuario(usuario_id):
    return ver_detalle_usuario_admin(usuario_id)

@admin_bp.route("/promociones")
@roles_required("Administrador")
def promociones():
    return ver_promociones_admin()


@admin_bp.route("/promociones/crear", methods=["POST"])
@roles_required("Administrador")
def crear_promocion():
    return crear_promocion_admin()


@admin_bp.route("/promociones/estado/<int:promocion_id>/<int:estado_actual>", methods=["POST"])
@roles_required("Administrador")
def cambiar_estado_promocion_route(promocion_id, estado_actual):
    return cambiar_estado_promocion_admin(promocion_id, estado_actual)

@admin_bp.route("/productos/<int:producto_id>/lote", methods=["POST"])
@roles_required("Administrador")
def agregar_lote_producto(producto_id):
    return agregar_lote_producto_admin(producto_id)


@admin_bp.route("/categorias")
@roles_required("Administrador")
def categorias():
    return ver_categorias_admin()


@admin_bp.route("/categorias/crear", methods=["POST"])
@roles_required("Administrador")
def crear_categoria():
    return crear_categoria_admin()


@admin_bp.route("/categorias/editar/<int:cat_id>", methods=["POST"])
@roles_required("Administrador")
def editar_categoria(cat_id):
    return editar_categoria_admin(cat_id)


@admin_bp.route("/categorias/eliminar/<int:cat_id>", methods=["POST"])
@roles_required("Administrador")
def eliminar_categoria_route(cat_id):
    return eliminar_categoria_admin(cat_id)


@admin_bp.route("/auditoria")
@roles_required("Administrador")
def auditoria():
    return ver_auditoria_admin()


@admin_bp.route("/promociones/eliminar/<int:promocion_id>", methods=["POST"])
@roles_required("Administrador")
def eliminar_promocion_route(promocion_id):
    return eliminar_promocion_admin(promocion_id)


@admin_bp.route("/apariencia")
@roles_required("Administrador")
def apariencia():
    return apariencia_admin()