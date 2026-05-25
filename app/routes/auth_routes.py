from flask import Blueprint, request
from app.controllers.auth_controller import (
    mostrar_login,
    mostrar_register,
    procesar_register,
    procesar_login,
    logout
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        return procesar_login()

    return mostrar_login()


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        return procesar_register()

    return mostrar_register()


@auth_bp.route("/logout")
def cerrar_sesion():
    return logout()