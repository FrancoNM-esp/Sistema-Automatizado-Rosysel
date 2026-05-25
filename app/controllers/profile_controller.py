from flask import render_template, session, request, redirect, url_for, flash
from app.services.audit_service import registrar_auditoria_segura
from app.models.user_model import (
    obtener_compras_usuario,
    obtener_detalle_compra,
    obtener_usuario_por_id,
    actualizar_usuario_perfil,
    correo_pertenece_a_otro_usuario
)
from app.models.phone_model import (
    obtener_telefonos_usuario,
    agregar_telefono_usuario,
    eliminar_telefono_usuario,
    marcar_telefono_principal,
    actualizar_telefono_usuario
)
from app.models.address_model import (
    obtener_direcciones_usuario,
    obtener_distritos,
    agregar_direccion_usuario,
    eliminar_direccion_usuario,
    marcar_direccion_principal,
    actualizar_direccion_usuario
)
from app.services.email_service import (
    enviar_correo_telefono_agregado,
    enviar_correo_telefono_editado,
    enviar_correo_direccion_agregada,
    enviar_correo_direccion_editada
)


def ver_perfil():
    return render_template("profile/profile.html")

def ver_editar_perfil():
    usuario_id = session.get("usuario_id")
    usuario = obtener_usuario_por_id(usuario_id)

    if not usuario:
        flash("No se pudo cargar la información del usuario.", "danger")
        return redirect(url_for("profile.perfil"))

    return render_template("profile/edit_profile.html", usuario=usuario)


def guardar_editar_perfil():
    usuario_id = session.get("usuario_id")

    nombres = request.form.get("nombres", "").strip()
    apellido_paterno = request.form.get("apellido_paterno", "").strip()
    apellido_materno = request.form.get("apellido_materno", "").strip()
    correo = request.form.get("correo", "").strip()

    usuario = obtener_usuario_por_id(usuario_id)

    if not usuario:
        flash("No se pudo cargar la información del usuario.", "danger")
        return redirect(url_for("profile.perfil"))

    if not nombres or not apellido_paterno or not apellido_materno or not correo:
        flash("Debe completar todos los campos obligatorios.", "warning")
        return render_template("profile/edit_profile.html", usuario=usuario)

    if correo_pertenece_a_otro_usuario(correo, usuario_id):
        flash("Ese correo ya está siendo usado por otro usuario.", "warning")
        usuario["usuNombres"] = nombres
        usuario["usuApellidoPaterno"] = apellido_paterno
        usuario["usuApellidoMaterno"] = apellido_materno
        usuario["usuCorreo"] = correo
        return render_template("profile/edit_profile.html", usuario=usuario)

    actualizado = actualizar_usuario_perfil(
        usuario_id,
        nombres,
        apellido_paterno,
        apellido_materno,
        correo
    )

    if actualizado:
        session["nombres"] = nombres
        session["apellido_paterno"] = apellido_paterno
        session["apellido_materno"] = apellido_materno
        session["correo"] = correo

        flash("Perfil actualizado correctamente.", "success")
    else:
        flash("No se pudo actualizar el perfil.", "danger")

    return redirect(url_for("profile.perfil"))


def ver_telefonos():
    usuario_id = session.get("usuario_id")
    telefonos = obtener_telefonos_usuario(usuario_id)
    return render_template("profile/phones.html", telefonos=telefonos)


def guardar_telefono():
    usuario_id = session.get("usuario_id")

    tipo_telefono = request.form.get("tipo_telefono", "").strip()
    telefono = request.form.get("telefono", "").strip()
    principal = 1 if request.form.get("principal") == "1" else 0

    if not tipo_telefono or not telefono:
        flash("Debe completar el tipo y número de teléfono.", "warning")
        return redirect(url_for("profile.telefonos"))

    if not telefono.isdigit() or len(telefono) != 9:
        flash("El teléfono debe tener exactamente 9 dígitos numéricos.", "warning")
        return redirect(url_for("profile.telefonos"))

    agregado = agregar_telefono_usuario(usuario_id, tipo_telefono, telefono, principal)

    if agregado:
        enviar_correo_telefono_agregado(
            session.get("correo"),
            session.get("nombres"),
            telefono
        )

        registrar_auditoria_segura(
            accion="AGREGAR_TELEFONO",
            modulo="Perfil",
            descripcion=f"Teléfono agregado: {telefono} ({tipo_telefono})",
        )

        flash("Teléfono agregado correctamente.", "success")
    else:
        flash("No se pudo agregar el teléfono.", "danger")

    return redirect(url_for("profile.telefonos"))


def quitar_telefono(tel_id):
    usuario_id = session.get("usuario_id")
    eliminado = eliminar_telefono_usuario(tel_id, usuario_id)

    if eliminado:
        flash("Teléfono eliminado correctamente.", "info")
    else:
        flash("No se pudo eliminar el teléfono.", "danger")

    return redirect(url_for("profile.telefonos"))


def ver_direcciones():
    usuario_id = session.get("usuario_id")
    direcciones = obtener_direcciones_usuario(usuario_id)
    distritos = obtener_distritos()

    return render_template(
        "profile/addresses.html",
        direcciones=direcciones,
        distritos=distritos
    )


def guardar_direccion():
    usuario_id = session.get("usuario_id")

    distrito_id = request.form.get("distrito_id", "").strip()
    tipo_direccion = request.form.get("tipo_direccion", "").strip()
    direccion = request.form.get("direccion", "").strip()
    referencia = request.form.get("referencia", "").strip()
    principal = 1 if request.form.get("principal") == "1" else 0

    if not distrito_id or not tipo_direccion or not direccion:
        flash("Debe completar los campos obligatorios de la dirección.", "warning")
        return redirect(url_for("profile.direcciones"))

    agregado = agregar_direccion_usuario(
        usuario_id,
        distrito_id,
        tipo_direccion,
        direccion,
        referencia,
        principal
    )

    if agregado:
        enviar_correo_direccion_agregada(
            session.get("correo"),
            session.get("nombres"),
            direccion
        )

        registrar_auditoria_segura(
            accion="AGREGAR_DIRECCION",
            modulo="Perfil",
            descripcion=f"Dirección agregada: {direccion} ({tipo_direccion})",
        )

        flash("Dirección agregada correctamente.", "success")
    else:
        flash("No se pudo agregar la dirección.", "danger")

    return redirect(url_for("profile.direcciones"))


def quitar_direccion(dir_id):
    usuario_id = session.get("usuario_id")
    eliminado = eliminar_direccion_usuario(dir_id, usuario_id)

    if eliminado:
        flash("Dirección eliminada correctamente.", "info")
    else:
        flash("No se pudo eliminar la dirección.", "danger")

    return redirect(url_for("profile.direcciones"))

def ver_pedidos():
    usuario_id = session.get("usuario_id")
    compras = obtener_compras_usuario(usuario_id)

    return render_template("profile/orders.html", compras=compras)


def ver_detalle_pedido(venta_id):
    usuario_id = session.get("usuario_id")

    compras = obtener_compras_usuario(usuario_id)

    compra = None
    for item in compras:
        if int(item["venID"]) == int(venta_id):
            compra = item
            break

    if not compra:
        flash("No se encontró el pedido solicitado.", "warning")
        return redirect(url_for("profile.pedidos"))

    detalles = obtener_detalle_compra(venta_id)

    return render_template(
        "profile/order_detail.html",
        compra=compra,
        detalles=detalles
    )

def hacer_telefono_principal(tel_id):
    usuario_id = session.get("usuario_id")

    actualizado = marcar_telefono_principal(tel_id, usuario_id)

    if actualizado:
        flash("Teléfono marcado como principal.", "success")
    else:
        flash("No se pudo marcar el teléfono como principal.", "danger")

    return redirect(url_for("profile.telefonos"))


def hacer_direccion_principal(dir_id):
    usuario_id = session.get("usuario_id")

    actualizado = marcar_direccion_principal(dir_id, usuario_id)

    if actualizado:
        flash("Dirección marcada como principal.", "success")
    else:
        flash("No se pudo marcar la dirección como principal.", "danger")

    return redirect(url_for("profile.direcciones"))

def editar_telefono(tel_id):
    usuario_id = session.get("usuario_id")

    tipo_telefono = request.form.get("tipo_telefono", "").strip()
    telefono = request.form.get("telefono", "").strip()
    principal = 1 if request.form.get("principal") == "1" else 0

    if not tipo_telefono or not telefono:
        flash("Debe completar todos los campos del teléfono.", "warning")
        return redirect(url_for("profile.telefonos"))

    if not telefono.isdigit() or len(telefono) != 9:
        flash("El teléfono debe tener exactamente 9 dígitos numéricos.", "warning")
        return redirect(url_for("profile.telefonos"))

    actualizado = actualizar_telefono_usuario(
        tel_id,
        usuario_id,
        tipo_telefono,
        telefono,
        principal
    )

    if actualizado:
        enviar_correo_telefono_editado(
            session.get("correo"),
            session.get("nombres"),
            telefono
        )

        registrar_auditoria_segura(
            accion="EDITAR_TELEFONO",
            modulo="Perfil",
            descripcion=f"Teléfono editado: {telefono} ({tipo_telefono})",
        )

        flash("Teléfono actualizado correctamente.", "success")
    else:
        flash("No se pudo actualizar el teléfono.", "danger")

    return redirect(url_for("profile.telefonos"))


def editar_direccion(dir_id):
    usuario_id = session.get("usuario_id")

    distrito_id = request.form.get("distrito_id", "").strip()
    tipo_direccion = request.form.get("tipo_direccion", "").strip()
    direccion = request.form.get("direccion", "").strip()
    referencia = request.form.get("referencia", "").strip()
    principal = 1 if request.form.get("principal") == "1" else 0

    if not distrito_id or not tipo_direccion or not direccion:
        flash("Debe completar los campos obligatorios de la dirección.", "warning")
        return redirect(url_for("profile.direcciones"))

    actualizado = actualizar_direccion_usuario(
        dir_id,
        usuario_id,
        distrito_id,
        tipo_direccion,
        direccion,
        referencia,
        principal
    )

    if actualizado:
        enviar_correo_direccion_editada(
            session.get("correo"),
            session.get("nombres"),
            direccion
        )

        registrar_auditoria_segura(
            accion="EDITAR_DIRECCION",
            modulo="Perfil",
            descripcion=f"Dirección editada: {direccion} ({tipo_direccion})",
        )

        flash("Dirección actualizada correctamente.", "success")
    else:
        flash("No se pudo actualizar la dirección.", "danger")

    return redirect(url_for("profile.direcciones"))