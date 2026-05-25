from flask import render_template, request, redirect, url_for, flash, session
from app.services.audit_service import registrar_auditoria_segura
from app.models.payment_model import registrar_pago, obtener_total_venta
from app.models.sale_model import finalizar_venta_desde_carrito
from app.services.payment_service import crear_preferencia_mercadopago
from app.models.receipt_model import registrar_boleta, registrar_factura
import random
from datetime import datetime


def generar_numero_operacion():
    fecha = datetime.now().strftime("%Y%m%d")
    numero_random = random.randint(100000, 999999)
    return f"OPE-{fecha}-{numero_random}"


def vista_pago(venta_id):
    venta = obtener_total_venta(venta_id)

    if not venta:
        flash("Venta no encontrada.", "danger")
        return redirect(url_for("home.inicio"))

    preference_id = crear_preferencia_mercadopago(
        venta_id,
        venta["venTotal"]
    )

    return render_template(
        "payment/payment.html",
        compra=venta,
        venta_id=venta_id,
        total=venta["venTotal"],
        telefono=venta.get("telefono"),
        direccion=venta.get("direccion"),
        preference_id=preference_id
    )


def procesar_pago():
    usuario_id = session.get("usuario_id")
    venta_id = request.form.get("venta_id")
    metodo_pago = request.form.get("metodo_pago")

    venta = obtener_total_venta(venta_id)

    if not venta:
        flash("Error con la venta.", "danger")
        return redirect(url_for("home.inicio"))

    if not metodo_pago:
        flash("Debe seleccionar un método de pago.", "warning")
        return redirect(url_for("payment.pagar", venta_id=venta_id))

    tipo_comprobante = request.form.get("tipo_comprobante", "").strip()
    dni = request.form.get("dni", "").strip()
    ruc = request.form.get("ruc", "").strip()
    razon_social = request.form.get("razon_social", "").strip()

    if tipo_comprobante not in ["1", "2"]:
        flash("Debe seleccionar un tipo de comprobante.", "warning")
        return redirect(url_for("payment.pagar", venta_id=venta_id))

    if tipo_comprobante == "1":
        if not dni.isdigit() or len(dni) != 8:
            flash("El DNI debe tener exactamente 8 dígitos.", "warning")
            return redirect(url_for("payment.pagar", venta_id=venta_id))

    if tipo_comprobante == "2":
        if not ruc.isdigit() or len(ruc) != 11:
            flash("El RUC debe tener exactamente 11 dígitos.", "warning")
            return redirect(url_for("payment.pagar", venta_id=venta_id))

        if not razon_social:
            flash("Debe ingresar la razón social.", "warning")
            return redirect(url_for("payment.pagar", venta_id=venta_id))

    numero_operacion = generar_numero_operacion()

    pago_ok = registrar_pago(
        venta_id,
        metodo_pago,
        venta["venTotal"],
        numero_operacion,
        None
    )

    if not pago_ok:
        flash("Error al registrar el pago.", "danger")
        return redirect(url_for("payment.pagar", venta_id=venta_id))

    registrar_auditoria_segura(
        accion="REGISTRAR_PAGO",
        modulo="Pagos",
        descripcion=f"Pago registrado para venta #{venta_id}. Método: {metodo_pago}. Op: {numero_operacion}",
    )

    resultado_final = finalizar_venta_desde_carrito(usuario_id, venta_id)

    if not resultado_final["ok"]:
        flash(resultado_final["mensaje"], "danger")
        return redirect(url_for("payment.pagar", venta_id=venta_id))

    if tipo_comprobante == "1":
        comprobante = registrar_boleta(venta_id)
        ruta_comprobante = "receipt.boleta"
        tipo_doc = "Boleta"
    else:
        comprobante = registrar_factura(venta_id, ruc, razon_social)
        ruta_comprobante = "receipt.factura"
        tipo_doc = "Factura"

    if not comprobante:
        flash("El pago se registró, pero ocurrió un error al generar el comprobante.", "danger")
        return redirect(url_for("profile.pedidos"))

    registrar_auditoria_segura(
        accion=f"GENERAR_{tipo_doc.upper()}",
        modulo="Comprobantes",
        descripcion=f"{tipo_doc} generada para venta #{venta_id}. N°: {comprobante.get('comNumero', '')}",
    )

    flash("Pago registrado y comprobante generado correctamente.", "success")
    return redirect(url_for(ruta_comprobante, venta_id=venta_id))