import re
from werkzeug.security import check_password_hash
from app.models.user_model import (
    buscar_usuario_por_username,
    buscar_usuario_por_correo,
    buscar_usuario_por_dni,
    buscar_usuario_por_username_o_correo
)


def validar_registro(data):
    errores = []

    username = data.get("username", "").strip()
    dni = data.get("dni", "").strip()
    nombres = data.get("nombres", "").strip()
    apellido_paterno = data.get("apellido_paterno", "").strip()
    apellido_materno = data.get("apellido_materno", "").strip()
    fecha_nacimiento = data.get("fecha_nacimiento", "").strip()
    genero = data.get("genero", "").strip()
    correo = data.get("correo", "").strip()
    password = data.get("password", "").strip()
    confirm_password = data.get("confirm_password", "").strip()

    if not username:
        errores.append("El nombre de usuario es obligatorio.")
    if not dni:
        errores.append("El DNI es obligatorio.")
    if not nombres:
        errores.append("Los nombres son obligatorios.")
    if not apellido_paterno:
        errores.append("El apellido paterno es obligatorio.")
    if not apellido_materno:
        errores.append("El apellido materno es obligatorio.")
    if not fecha_nacimiento:
        errores.append("La fecha de nacimiento es obligatoria.")
    if not genero:
        errores.append("Debe seleccionar un género.")
    if not correo:
        errores.append("El correo electrónico es obligatorio.")
    if not password:
        errores.append("La contraseña es obligatoria.")
    if not confirm_password:
        errores.append("Debe confirmar la contraseña.")

    if dni and (not dni.isdigit() or len(dni) != 8):
        errores.append("El DNI debe tener exactamente 8 dígitos.")

    patron_correo = r"^[^@]+@[^@]+\.[^@]+$"
    if correo and not re.match(patron_correo, correo):
        errores.append("El correo electrónico no es válido.")

    if password and len(password) < 8:
        errores.append("La contraseña debe tener al menos 8 caracteres.")

    if password and confirm_password and password != confirm_password:
        errores.append("Las contraseñas no coinciden.")

    if username and buscar_usuario_por_username(username):
        errores.append("El nombre de usuario ya está registrado.")

    if correo and buscar_usuario_por_correo(correo):
        errores.append("El correo electrónico ya está registrado.")

    if dni and buscar_usuario_por_dni(dni):
        errores.append("El DNI ya está registrado.")

    return errores


def validar_login(data):
    errores = []

    usuario_o_correo = data.get("usuario", "").strip()
    password = data.get("password", "").strip()

    if not usuario_o_correo:
        errores.append("Debe ingresar su nombre de usuario o correo electrónico.")

    if not password:
        errores.append("Debe ingresar su contraseña.")

    if errores:
        return {"ok": False, "errores": errores, "usuario": None}

    usuario = buscar_usuario_por_username_o_correo(usuario_o_correo)

    if not usuario:
        errores.append("El usuario o correo no existe.")
        return {"ok": False, "errores": errores, "usuario": None}

    if int(usuario["estadoUsuarioID"]) != 1:
        errores.append("Tu cuenta está inactiva.")
        return {"ok": False, "errores": errores, "usuario": None}

    if not check_password_hash(usuario["usuContrasena"], password):
        errores.append("La contraseña es incorrecta.")
        return {"ok": False, "errores": errores, "usuario": None}

    return {"ok": True, "errores": [], "usuario": usuario}