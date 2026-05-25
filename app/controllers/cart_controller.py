from flask import render_template, redirect, url_for, flash, session
from app.models.cart_model import (
    obtener_o_crear_carrito_activo,
    obtener_detalle_carrito,
    obtener_detalle_por_id,
    agregar_producto_nuevo_al_carrito,
    actualizar_detalle_carrito,
    obtener_productos_del_carrito,
    eliminar_producto_del_carrito,
    obtener_precio_actual_producto,
    sincronizar_precios_carrito,
    obtener_stock_disponible_producto
)
from app.models.product_model import obtener_producto_simple_por_id


def agregar_al_carrito(producto_id):
    usuario_id = session.get("usuario_id")

    if not usuario_id:
        flash("Debes iniciar sesión para agregar productos al carrito.", "warning")
        return redirect(url_for("auth.login"))

    producto_simple = obtener_producto_simple_por_id(producto_id)

    if not producto_simple or int(producto_simple["estadoProductoID"]) != 1:
        flash("El producto no existe o no está disponible.", "warning")
        return redirect(url_for("product.lista_productos"))

    stock_disponible = obtener_stock_disponible_producto(producto_id)
    if stock_disponible <= 0:
        flash("Este producto no tiene stock disponible actualmente.", "warning")
        return redirect(url_for("product.detalle_producto", producto_id=producto_id))

    producto_precio = obtener_precio_actual_producto(producto_id)

    if not producto_precio:
        flash("No se pudo obtener el precio actual del producto.", "danger")
        return redirect(url_for("product.detalle_producto", producto_id=producto_id))

    precio_unitario = (
        float(producto_precio["precioDescuento"])
        if producto_precio["precioDescuento"] is not None
        else float(producto_precio["proPrecioVenta"])
    )

    carrito_id = obtener_o_crear_carrito_activo(usuario_id)

    if not carrito_id:
        flash("No se pudo preparar el carrito.", "danger")
        return redirect(url_for("product.detalle_producto", producto_id=producto_id))

    detalle_existente = obtener_detalle_carrito(carrito_id, producto_id)

    if detalle_existente:
        nueva_cantidad = int(detalle_existente["decCantidad"]) + 1

        if nueva_cantidad > stock_disponible:
            flash(f"No puedes agregar más de {stock_disponible} unidades de este producto.", "warning")
            return redirect(url_for("cart.ver_carrito"))

        actualizado = actualizar_detalle_carrito(
            detalle_existente["decID"],
            nueva_cantidad,
            precio_unitario
        )

        if actualizado:
            flash("Se aumentó la cantidad del producto en el carrito.", "success")
        else:
            flash("No se pudo actualizar el carrito.", "danger")
    else:
        agregado = agregar_producto_nuevo_al_carrito(
            carrito_id,
            producto_id,
            1,
            precio_unitario
        )

        if agregado:
            flash("Producto agregado al carrito correctamente.", "success")
        else:
            flash("No se pudo agregar el producto al carrito.", "danger")

    return redirect(url_for("cart.ver_carrito"))


def aumentar_cantidad_producto(dec_id):
    usuario_id = session.get("usuario_id")

    if not usuario_id:
        flash("Debes iniciar sesión.", "warning")
        return redirect(url_for("auth.login"))

    detalle = obtener_detalle_por_id(dec_id)

    if not detalle:
        flash("No se encontró el producto del carrito.", "warning")
        return redirect(url_for("cart.ver_carrito"))

    producto_id = detalle["productoID"]
    stock_disponible = obtener_stock_disponible_producto(producto_id)

    nueva_cantidad = int(detalle["decCantidad"]) + 1

    if nueva_cantidad > stock_disponible:
        flash(f"No puedes agregar más de {stock_disponible} unidades de este producto.", "warning")
        return redirect(url_for("cart.ver_carrito"))

    producto_precio = obtener_precio_actual_producto(producto_id)

    precio_unitario = (
        float(producto_precio["precioDescuento"])
        if producto_precio and producto_precio["precioDescuento"] is not None
        else float(detalle["decPrecioUnitario"])
    )

    actualizado = actualizar_detalle_carrito(dec_id, nueva_cantidad, precio_unitario)

    if actualizado:
        flash("Cantidad aumentada correctamente.", "success")
    else:
        flash("No se pudo aumentar la cantidad.", "danger")

    return redirect(url_for("cart.ver_carrito"))


def disminuir_cantidad_producto(dec_id):
    usuario_id = session.get("usuario_id")

    if not usuario_id:
        flash("Debes iniciar sesión.", "warning")
        return redirect(url_for("auth.login"))

    detalle = obtener_detalle_por_id(dec_id)

    if not detalle:
        flash("No se encontró el producto del carrito.", "warning")
        return redirect(url_for("cart.ver_carrito"))

    nueva_cantidad = int(detalle["decCantidad"]) - 1

    if nueva_cantidad <= 0:
        eliminado = eliminar_producto_del_carrito(dec_id)

        if eliminado:
            flash("Producto eliminado del carrito.", "info")
        else:
            flash("No se pudo eliminar el producto.", "danger")

        return redirect(url_for("cart.ver_carrito"))

    producto_precio = obtener_precio_actual_producto(detalle["productoID"])

    precio_unitario = (
        float(producto_precio["precioDescuento"])
        if producto_precio and producto_precio["precioDescuento"] is not None
        else float(detalle["decPrecioUnitario"])
    )

    actualizado = actualizar_detalle_carrito(dec_id, nueva_cantidad, precio_unitario)

    if actualizado:
        flash("Cantidad disminuida correctamente.", "success")
    else:
        flash("No se pudo disminuir la cantidad.", "danger")

    return redirect(url_for("cart.ver_carrito"))


def ver_carrito():
    usuario_id = session.get("usuario_id")

    if not usuario_id:
        flash("Debes iniciar sesión para ver tu carrito.", "warning")
        return redirect(url_for("auth.login"))

    sincronizar_precios_carrito(usuario_id)

    productos = obtener_productos_del_carrito(usuario_id)
    subtotal_general = sum(float(producto["decSubtotal"]) for producto in productos)

    return render_template(
        "cart/cart.html",
        productos=productos,
        subtotal_general=subtotal_general
    )


def quitar_del_carrito(dec_id):
    eliminado = eliminar_producto_del_carrito(dec_id)

    if eliminado:
        flash("Producto eliminado del carrito.", "info")
    else:
        flash("No se pudo eliminar el producto del carrito.", "danger")

    return redirect(url_for("cart.ver_carrito"))