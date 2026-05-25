from flask import render_template, request, redirect, url_for, flash, current_app
from app.services.audit_service import registrar_auditoria_segura
from app.models.seller_model import (
    obtener_ventas_para_vendedor,
    obtener_venta_detalle_para_vendedor,
    obtener_productos_de_venta,
    actualizar_entrega_vendedor
)
from app.services.upload_service import guardar_archivo


def ver_dashboard_vendedor():
    ventas = obtener_ventas_para_vendedor()
    return render_template("seller/dashboard.html", ventas=ventas)


def ver_detalle_venta_vendedor(venta_id):
    venta = obtener_venta_detalle_para_vendedor(venta_id)

    if not venta:
        flash("La venta no existe.", "warning")
        return redirect(url_for("seller.dashboard"))

    productos = obtener_productos_de_venta(venta_id)

    return render_template(
        "seller/sale_detail.html",
        venta=venta,
        productos=productos
    )


def guardar_actualizacion_venta(venta_id):
    estado_envio_id = request.form.get("estado_envio_id")
    codigo_rastreo = request.form.get("codigo_rastreo", "").strip()
    codigo_recojo = request.form.get("codigo_recojo", "").strip()
    mensaje_vendedor = request.form.get("mensaje_vendedor", "").strip()

    archivo = request.files.get("imagen_evidencia")
    ruta_imagen = None

    if archivo and archivo.filename != "":
        ruta_imagen = guardar_archivo(
            archivo,
            "evidencias_envio",
            current_app.config["UPLOAD_FOLDER"]
        )

        if not ruta_imagen:
            flash("La evidencia subida no es válida.", "warning")
            return redirect(url_for("seller.detalle_venta", venta_id=venta_id))

    actualizado = actualizar_entrega_vendedor(
        venta_id=venta_id,
        estado_envio_id=estado_envio_id,
        codigo_rastreo=codigo_rastreo if codigo_rastreo else None,
        codigo_recojo=codigo_recojo if codigo_recojo else None,
        imagen_evidencia=ruta_imagen,
        mensaje_vendedor=mensaje_vendedor if mensaje_vendedor else None
    )

    if actualizado:
        registrar_auditoria_segura(
            accion="ACTUALIZAR_ENTREGA",
            modulo="Vendedor",
            descripcion=f"Entrega actualizada para venta #{venta_id}. Estado envío ID: {estado_envio_id}",
        )
        flash("Datos de la entrega actualizados correctamente.", "success")
    else:
        flash("No se pudo actualizar la entrega.", "danger")

    return redirect(url_for("seller.detalle_venta", venta_id=venta_id))