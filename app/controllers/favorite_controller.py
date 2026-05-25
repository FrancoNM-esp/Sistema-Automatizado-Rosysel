from flask import render_template, redirect, url_for, flash, session
from app.models.favorite_model import (
    buscar_favorito,
    agregar_favorito,
    obtener_favoritos_por_usuario,
    eliminar_favorito
)
from app.models.product_model import obtener_producto_simple_por_id


def agregar_a_favoritos(producto_id):
    usuario_id = session.get("usuario_id")

    producto = obtener_producto_simple_por_id(producto_id)

    if not producto or int(producto["estadoProductoID"]) != 1:
        flash("El producto no existe o no está disponible.", "warning")
        return redirect(url_for("product.lista_productos"))

    favorito_existente = buscar_favorito(usuario_id, producto_id)

    if favorito_existente:
        flash("Este producto ya está en tus favoritos.", "info")
        return redirect(url_for("favorite.ver_favoritos"))

    agregado = agregar_favorito(usuario_id, producto_id)

    if agregado:
        flash("Producto agregado a favoritos correctamente.", "success")
    else:
        flash("No se pudo agregar el producto a favoritos.", "danger")

    return redirect(url_for("favorite.ver_favoritos"))


def ver_favoritos():
    usuario_id = session.get("usuario_id")
    favoritos = obtener_favoritos_por_usuario(usuario_id)

    return render_template("favorites/list.html", favoritos=favoritos)


def quitar_de_favoritos(fav_id):
    eliminado = eliminar_favorito(fav_id)

    if eliminado:
        flash("Producto eliminado de favoritos.", "info")
    else:
        flash("No se pudo eliminar el favorito.", "danger")

    return redirect(url_for("favorite.ver_favoritos"))