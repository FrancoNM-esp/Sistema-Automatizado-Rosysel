from flask import render_template, flash, redirect, url_for, request
from app.services.audit_service import registrar_auditoria_segura
from app.models.sale_model import obtener_detalle_completo_venta
from flask import make_response
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
#logo:
from reportlab.lib.utils import ImageReader
import os
from app.models.receipt_model import (
    registrar_boleta,
    registrar_factura,
    obtener_comprobante_por_venta
)


def vista_tipo_comprobante(venta_id):
    comprobante = obtener_comprobante_por_venta(venta_id)

    if comprobante:
        if int(comprobante["tipoComprobanteID"]) == 1:
            return redirect(url_for("receipt.boleta", venta_id=venta_id))
        else:
            return redirect(url_for("receipt.factura", venta_id=venta_id))

    return render_template("receipt/receipt_type.html", venta_id=venta_id)


def procesar_tipo_comprobante():
    venta_id = request.form.get("venta_id")
    tipo_comprobante = request.form.get("tipo_comprobante", "").strip()

    dni = request.form.get("dni", "").strip()
    ruc = request.form.get("ruc", "").strip()
    razon_social = request.form.get("razon_social", "").strip()

    # BOLETA
    if tipo_comprobante == "1":

        if not dni:
            flash("Debe ingresar DNI para boleta.", "warning")
            return render_template(
                "receipt/receipt_type.html",
                venta_id=venta_id,
                tipo_comprobante_seleccionado=tipo_comprobante
            )

        if not dni.isdigit() or len(dni) != 8:
            flash("El DNI debe tener exactamente 8 dígitos.", "warning")
            return render_template(
                "receipt/receipt_type.html",
                venta_id=venta_id,
                tipo_comprobante_seleccionado=tipo_comprobante
            )

        comprobante = registrar_boleta(venta_id)

        if not comprobante:
            flash("Error al generar la boleta.", "danger")
            return redirect(url_for("home.inicio"))

        registrar_auditoria_segura(
            accion="GENERAR_BOLETA",
            modulo="Comprobantes",
            descripcion=f"Boleta generada para venta #{venta_id}. N°: {comprobante.get('comNumero', '')}",
        )

        flash("Boleta generada correctamente.", "success")
        return redirect(url_for("receipt.boleta", venta_id=venta_id))

    # FACTURA
    elif tipo_comprobante == "2":

        if not ruc or not razon_social:
            flash("Debe completar RUC y razón social.", "warning")
            return render_template(
                "receipt/receipt_type.html",
                venta_id=venta_id,
                tipo_comprobante_seleccionado=tipo_comprobante,
                ruc=ruc,
                razon_social=razon_social
            )

        if not ruc.isdigit() or len(ruc) != 11:
            flash("El RUC debe tener exactamente 11 dígitos.", "warning")
            return render_template(
                "receipt/receipt_type.html",
                venta_id=venta_id,
                tipo_comprobante_seleccionado=tipo_comprobante,
                ruc=ruc,
                razon_social=razon_social
            )

        comprobante = registrar_factura(venta_id, ruc, razon_social)

        if not comprobante:
            flash("Error al generar la factura.", "danger")
            return redirect(url_for("home.inicio"))

        registrar_auditoria_segura(
            accion="GENERAR_FACTURA",
            modulo="Comprobantes",
            descripcion=f"Factura generada para venta #{venta_id}. RUC: {ruc}. N°: {comprobante.get('comNumero', '')}",
        )

        flash("Factura generada correctamente.", "success")
        return redirect(url_for("receipt.factura", venta_id=venta_id))

    flash("Debe seleccionar un tipo válido.", "warning")
    return render_template("receipt/receipt_type.html", venta_id=venta_id)


def generar_boleta(venta_id):
    comprobante = obtener_comprobante_por_venta(venta_id)

    if not comprobante:
        comprobante = registrar_boleta(venta_id)

    if not comprobante:
        flash("Error al generar la boleta.", "danger")
        return redirect(url_for("home.inicio"))

    return render_template(
        "receipt/boleta.html",
        numero=comprobante["comNumero"],
        venta_id=venta_id
    )


def generar_factura(venta_id):
    comprobante = obtener_comprobante_por_venta(venta_id)

    if not comprobante or int(comprobante["tipoComprobanteID"]) != 2:
        flash("No existe una factura registrada para esta venta.", "warning")
        return redirect(url_for("receipt.tipo_comprobante", venta_id=venta_id))

    return render_template(
        "receipt/factura.html",
        numero=comprobante["comNumero"],
        venta_id=venta_id,
        ruc=comprobante["comRuc"],
        razon_social=comprobante["comRazonSocial"]
    )

def generar_pdf_comprobante(titulo, numero, venta_id, ruc=None, razon_social=None):
    venta, items = obtener_detalle_completo_venta(venta_id)

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    y = height - 60

    logo_path = os.path.abspath(
        os.path.join("app", "static", "img", "Logo.jpeg")
    )

    # ENCABEZADO
    try:
        logo = ImageReader(logo_path)
        pdf.drawImage(logo, 60, y - 45, width=65, height=65, mask="auto")
    except Exception as e:
        print("No se pudo cargar el logo:", e)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(140, y, "Rosysel V.G.")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(140, y - 18, "RUC: 12345678901")
    pdf.drawString(140, y - 33, "Dirección: Huancayo - Perú")
    pdf.drawString(140, y - 48, "Teléfono: 987654321")

    y -= 85

    pdf.setFont("Helvetica-Bold", 15)
    pdf.drawString(60, y, titulo)

    y -= 25
    pdf.setFont("Helvetica", 11)
    pdf.drawString(60, y, f"Número: {numero}")

    y -= 18
    pdf.drawString(60, y, f"Venta ID: #{venta_id}")

    if venta:
        y -= 18
        pdf.drawString(60, y, f"Fecha: {venta['venFechaRegistro']}")

        y -= 18
        pdf.drawString(
            60,
            y,
            f"Cliente: {venta['usuNombres']} {venta['usuApellidoPaterno']}"
        )

        y -= 18
        pdf.drawString(60, y, f"Tipo de entrega: {venta['tipoEntrega']}")

    if ruc:
        y -= 18
        pdf.drawString(60, y, f"RUC: {ruc}")

    if razon_social:
        y -= 18
        pdf.drawString(60, y, f"Razón social: {razon_social}")

    y -= 30
    pdf.line(60, y, width - 60, y)

    # TABLA
    y -= 25
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(60, y, "Producto")
    pdf.drawString(280, y, "Cant.")
    pdf.drawString(340, y, "Precio")
    pdf.drawString(430, y, "Subtotal")

    y -= 12
    pdf.line(60, y, width - 60, y)

    y -= 18
    pdf.setFont("Helvetica", 10)

    for item in items:
        pdf.drawString(60, y, str(item["proNombre"])[:32])
        pdf.drawString(285, y, str(item["devCantidad"]))
        pdf.drawString(340, y, f"S/. {float(item['devPrecioVenta']):.2f}")
        pdf.drawString(430, y, f"S/. {float(item['devSubtotal']):.2f}")
        y -= 18

        if y < 120:
            pdf.showPage()
            y = height - 60

    # TOTALES
    y -= 20
    pdf.line(60, y, width - 60, y)

    if venta:
        y -= 25
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(340, y, "Subtotal:")
        pdf.drawString(430, y, f"S/. {float(venta['venSubtotal']):.2f}")

        y -= 18
        pdf.drawString(340, y, "Delivery:")
        pdf.drawString(430, y, f"S/. {float(venta['venCostoDelivery']):.2f}")

        y -= 18
        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(340, y, "Total:")
        pdf.drawString(430, y, f"S/. {float(venta['venTotal']):.2f}")

    # MENSAJE FINAL
    y -= 45
    pdf.setFont("Helvetica", 10)
    pdf.drawString(60, y, "Este comprobante corresponde a la compra registrada en el sistema.")

    y -= 18
    pdf.drawString(60, y, "Gracias por comprar en Rosysel V.G.")

    pdf.showPage()
    pdf.save()

    buffer.seek(0)
    return buffer

def descargar_boleta_pdf(venta_id):
    comprobante = obtener_comprobante_por_venta(venta_id)

    if not comprobante:
        flash("No existe una boleta para descargar.", "warning")
        return redirect(url_for("receipt.boleta", venta_id=venta_id))

    pdf_buffer = generar_pdf_comprobante(
        "BOLETA ELECTRÓNICA",
        comprobante["comNumero"],
        venta_id
    )

    response = make_response(pdf_buffer.read())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = f"attachment; filename=boleta_{comprobante['comNumero']}.pdf"

    return response


def descargar_factura_pdf(venta_id):
    comprobante = obtener_comprobante_por_venta(venta_id)

    if not comprobante:
        flash("No existe una factura para descargar.", "warning")
        return redirect(url_for("receipt.factura", venta_id=venta_id))

    pdf_buffer = generar_pdf_comprobante(
        "FACTURA ELECTRÓNICA",
        comprobante["comNumero"],
        venta_id,
        comprobante["comRuc"],
        comprobante["comRazonSocial"]
    )

    response = make_response(pdf_buffer.read())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = f"attachment; filename=factura_{comprobante['comNumero']}.pdf"

    return response