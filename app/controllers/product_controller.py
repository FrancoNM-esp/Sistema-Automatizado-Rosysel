from flask import render_template, flash, redirect, url_for
from app.models.product_model import (
    obtener_productos,
    obtener_producto_por_id,
    obtener_imagenes_producto,
)
from database.connection import get_connection  # 👈 FALTABA


def actualizar_promociones_vencidas():
    connection = get_connection()
    cursor = connection.cursor()

    query = """
        UPDATE TP_PROMOCION
        SET estadoPromocionID = 3
        WHERE promFechaFin < CURDATE()
        AND estadoPromocionID = 1
    """

    cursor.execute(query)
    connection.commit()

    cursor.close()
    connection.close()


def listar_productos():
    actualizar_promociones_vencidas()  # 🔥 automático

    productos = obtener_productos()
    return render_template("products/list.html", productos=productos)


def ver_detalle_producto(producto_id):
    producto = obtener_producto_por_id(producto_id)

    if not producto:
        flash("El producto que intentas ver no existe o no está disponible.", "warning")
        return redirect(url_for("product.lista_productos"))

    imagenes = obtener_imagenes_producto(producto_id)

    return render_template(
        "products/detail.html",
        producto=producto,
        imagenes=imagenes
    )