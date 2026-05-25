from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash
from app.services.auth_service import validar_registro, validar_login
from app.services.email_service import enviar_correo_cuenta_creada
from app.services.audit_service import registrar_auditoria_segura
from app.models.user_model import crear_usuario
from app.models.ip_control_model import (
    ip_esta_bloqueada,
    registrar_intento_fallido_ip,
    limpiar_intentos_ip
)

def mostrar_login():
    return render_template("auth/login.html")


def mostrar_register():
    return render_template("auth/register.html")


def procesar_register():
    data = request.form
    errores = validar_registro(data)

    if errores:
        for error in errores:
            flash(error, "danger")
        return render_template("auth/register.html", form_data=data)

    usuario_data = {
        "username": data.get("username", "").strip(),
        "dni": data.get("dni", "").strip(),
        "nombres": data.get("nombres", "").strip(),
        "apellido_paterno": data.get("apellido_paterno", "").strip(),
        "apellido_materno": data.get("apellido_materno", "").strip(),
        "fecha_nacimiento": data.get("fecha_nacimiento", "").strip(),
        "genero": data.get("genero", "").strip(),
        "correo": data.get("correo", "").strip(),
        "password": generate_password_hash(data.get("password", "").strip())
    }

    creado = crear_usuario(usuario_data)

    if not creado:
        flash("Ocurrió un error al registrar el usuario en la base de datos.", "danger")
        return render_template("auth/register.html", form_data=data)

    enviar_correo_cuenta_creada(
        usuario_data["correo"],
        usuario_data["nombres"]
    )

    registrar_auditoria_segura(
        accion="REGISTRO_EXITOSO",
        modulo="Usuarios",
        descripcion=f"Nuevo usuario registrado: {usuario_data['username']}",
        usuario_id=None,
        usuario=usuario_data["username"],
        rol="Cliente",
    )

    flash("Usuario registrado correctamente. Ahora ya puedes iniciar sesión.", "success")
    return redirect(url_for("auth.login"))


def procesar_login():
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)

    if ip and "," in ip:
        ip = ip.split(",")[0].strip()

    if ip_esta_bloqueada(ip):
        registrar_auditoria_segura(
            accion="ACCESO_IP_BLOQUEADA",
            modulo="Autenticacion",
            descripcion="Intento de acceso desde IP bloqueada",
            usuario_id=None,
            usuario=None,
            rol=None,
            ip=ip,
        )
        flash("Tu IP ha sido bloqueada por demasiados intentos fallidos.", "danger")
        return render_template("auth/login.html")

    data = request.form
    resultado = validar_login(data)

    if not resultado["ok"]:
        registrar_auditoria_segura(
            accion="LOGIN_FALLIDO",
            modulo="Autenticacion",
            descripcion=f"Login fallido para: {data.get('username', '')}",
            usuario_id=None,
            usuario=data.get("username", ""),
            rol=None,
            ip=ip,
        )

        registrar_intento_fallido_ip(ip)

        # Detectar si la IP acaba de quedar bloqueada en este intento
        if ip_esta_bloqueada(ip):
            registrar_auditoria_segura(
                accion="IP_BLOQUEADA",
                modulo="Autenticacion",
                descripcion=f"IP {ip} bloqueada automáticamente por exceso de intentos fallidos",
                usuario_id=None,
                usuario=None,
                rol=None,
                ip=ip,
            )

        for error in resultado["errores"]:
            flash(error, "danger")

        flash("Intento fallido registrado. Al llegar a 5 intentos, la IP será bloqueada.", "warning")
        return render_template("auth/login.html", form_data=data)

    limpiar_intentos_ip(ip)

    usuario = resultado["usuario"]

    session["usuario_id"] = usuario["usuID"]
    session["username"] = usuario["usuUserName"]
    session["nombres"] = usuario["usuNombres"]
    session["apellido_paterno"] = usuario["usuApellidoPaterno"]
    session["apellido_materno"] = usuario["usuApellidoMaterno"]
    session["correo"] = usuario["usuCorreo"]
    session["rol_id"] = usuario["rolesID"]
    session["rol_nombre"] = usuario["rolNombre"]
    session["estado_usuario_id"] = usuario["estadoUsuarioID"]

    registrar_auditoria_segura(
        accion="LOGIN_EXITOSO",
        modulo="Autenticacion",
        descripcion=f"Sesión iniciada: {usuario['usuUserName']}",
        usuario_id=usuario["usuID"],
        usuario=usuario["usuUserName"],
        rol=usuario["rolNombre"],
        ip=ip,
    )

    flash(f"Bienvenido, {usuario['usuNombres']}. Has iniciado sesión correctamente.", "success")
    return redirect(url_for("home.inicio"))


def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("auth.login"))
