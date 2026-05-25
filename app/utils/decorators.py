from functools import wraps
from flask import session, flash, redirect, url_for


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("usuario_id"):
            flash("Debes iniciar sesión para acceder a esta sección.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped_view


def roles_required(*roles_permitidos):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if not session.get("usuario_id"):
                flash("Debes iniciar sesión para acceder a esta sección.", "warning")
                return redirect(url_for("auth.login"))

            rol_usuario = session.get("rol_nombre")

            if rol_usuario not in roles_permitidos:
                flash("No tienes permisos para acceder a esta sección.", "danger")
                return redirect(url_for("home.inicio"))

            return view(*args, **kwargs)
        return wrapped_view
    return decorator