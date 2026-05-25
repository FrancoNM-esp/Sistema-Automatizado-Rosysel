from flask_mail import Message
from app.extensions import mail


def enviar_correo(destinatario, asunto, cuerpo_texto, cuerpo_html=None):
    try:
        if not destinatario:
            print("No se envió correo: destinatario vacío.")
            return False

        msg = Message(
            subject=asunto,
            recipients=[destinatario],
            body=cuerpo_texto
        )

        if cuerpo_html:
            msg.html = cuerpo_html

        mail.send(msg)
        return True

    except Exception as e:
        print(f"Error al enviar correo: {e}")
        return False


def enviar_correo_cuenta_creada(destinatario, nombres):
    asunto = "Cuenta creada correctamente - Rosysel V.G."

    texto = f"""
Hola {nombres},

Tu cuenta en Rosysel V.G. fue creada correctamente.

Ya puedes iniciar sesión y realizar tus compras.

Gracias por registrarte.
Rosysel V.G.
"""

    html = f"""
    <div style="font-family: Arial, sans-serif; padding: 20px;">
        <h2 style="color:#d4145a;">Rosysel V.G.</h2>
        <p>Hola <strong>{nombres}</strong>,</p>
        <p>Tu cuenta fue creada correctamente.</p>
        <p>Ya puedes iniciar sesión y realizar tus compras.</p>
        <hr>
        <p style="color:#777;">Gracias por registrarte en Rosysel V.G.</p>
    </div>
    """

    return enviar_correo(destinatario, asunto, texto, html)


def enviar_correo_accion_cuenta(destinatario, nombres, titulo, detalle):
    asunto = f"{titulo} - Rosysel V.G."

    texto = f"""
Hola {nombres},

{detalle}

Si no realizaste esta acción, revisa tu cuenta o comunícate con soporte.

Rosysel V.G.
"""

    html = f"""
    <div style="font-family: Arial, sans-serif; padding: 20px;">
        <h2 style="color:#d4145a;">Rosysel V.G.</h2>
        <p>Hola <strong>{nombres}</strong>,</p>
        <p>{detalle}</p>
        <hr>
        <p style="color:#777;">
            Si no realizaste esta acción, revisa tu cuenta o comunícate con soporte.
        </p>
    </div>
    """

    return enviar_correo(destinatario, asunto, texto, html)


def enviar_correo_telefono_agregado(destinatario, nombres, telefono):
    return enviar_correo_accion_cuenta(
        destinatario,
        nombres,
        "Teléfono agregado a tu cuenta",
        f"Se agregó el teléfono <strong>{telefono}</strong> a tu cuenta."
    )


def enviar_correo_telefono_editado(destinatario, nombres, telefono):
    return enviar_correo_accion_cuenta(
        destinatario,
        nombres,
        "Teléfono actualizado en tu cuenta",
        f"Se actualizó tu teléfono registrado a <strong>{telefono}</strong>."
    )


def enviar_correo_direccion_agregada(destinatario, nombres, direccion):
    return enviar_correo_accion_cuenta(
        destinatario,
        nombres,
        "Dirección agregada a tu cuenta",
        f"Se agregó la dirección <strong>{direccion}</strong> a tu cuenta."
    )


def enviar_correo_direccion_editada(destinatario, nombres, direccion):
    return enviar_correo_accion_cuenta(
        destinatario,
        nombres,
        "Dirección actualizada en tu cuenta",
        f"Se actualizó tu dirección registrada a <strong>{direccion}</strong>."
    )