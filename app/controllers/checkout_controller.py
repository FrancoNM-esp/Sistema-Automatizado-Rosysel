from flask import render_template, session, redirect, url_for, flash, request
from app.services.audit_service import registrar_auditoria_segura
from app.models.cart_model import obtener_productos_del_carrito
from app.models.sale_model import crear_venta_base_desde_carrito
from app.models.profile_model import (
    obtener_telefono_principal,
    obtener_direccion_principal
)
from app.services.checkout_service import (
    calcular_total_checkout,
    validar_tipo_entrega
)


def resumen_compra():
    usuario_id = session.get("usuario_id")
    productos = obtener_productos_del_carrito(usuario_id)

    if not productos:
        flash("Tu carrito está vacío.", "warning")
        return redirect(url_for("cart.ver_carrito"))

    subtotal = sum(float(p["decSubtotal"]) for p in productos)

    return render_template(
        "checkout/summary.html",
        productos=productos,
        subtotal=subtotal,
        tipo_entrega_seleccionado=""
    )


def confirmar_compra():
    usuario_id = session.get("usuario_id")
    tipo_entrega_id = request.form.get("tipo_entrega", "").strip()

    productos = obtener_productos_del_carrito(usuario_id)

    if not productos:
        flash("Tu carrito está vacío.", "warning")
        return redirect(url_for("cart.ver_carrito"))

    if not validar_tipo_entrega(tipo_entrega_id):
        flash("Debes seleccionar un tipo de entrega válido.", "danger")
        subtotal = sum(float(p["decSubtotal"]) for p in productos)

        return render_template(
            "checkout/summary.html",
            productos=productos,
            subtotal=subtotal,
            tipo_entrega_seleccionado=tipo_entrega_id
        )

    telefono = obtener_telefono_principal(usuario_id)
    direccion = obtener_direccion_principal(usuario_id)

    if not telefono and not direccion:
        flash("Debes registrar un teléfono y una dirección antes de continuar.", "warning")
        return redirect(url_for("profile.perfil"))

    if not telefono:
        flash("Debes registrar un teléfono antes de continuar.", "warning")
        return redirect(url_for("profile.perfil"))

    if not direccion:
        flash("Debes registrar una dirección antes de continuar.", "warning")
        return redirect(url_for("profile.perfil"))

    subtotal = sum(float(p["decSubtotal"]) for p in productos)
    costo_delivery, total = calcular_total_checkout(subtotal, tipo_entrega_id)

    resultado = crear_venta_base_desde_carrito(
        usuario_id=usuario_id,
        tipo_entrega_id=int(tipo_entrega_id),
        subtotal=subtotal,
        costo_delivery=costo_delivery,
        total=total
    )

    if not resultado["ok"]:
        flash(resultado["mensaje"], "danger")

        return render_template(
            "checkout/summary.html",
            productos=productos,
            subtotal=subtotal,
            tipo_entrega_seleccionado=tipo_entrega_id
        )

    registrar_auditoria_segura(
        accion="CREAR_PEDIDO",
        modulo="Checkout",
        descripcion=f"Pedido #{resultado['venta_id']} creado. Total: S/. {total:.2f}",
    )

    flash("Pedido generado correctamente. Ahora registra tu pago.", "success")
    return redirect(url_for("payment.pagar", venta_id=resultado["venta_id"]))


def compra_exitosa(venta_id):
    return render_template("checkout/checkout_success.html", venta_id=venta_id)