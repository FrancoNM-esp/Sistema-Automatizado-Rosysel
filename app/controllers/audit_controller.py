from flask import render_template, request
from app.models.audit_model import obtener_auditorias_admin


def ver_auditoria_admin():
    filtro_usuario = request.args.get("usuario", "").strip()
    filtro_modulo = request.args.get("modulo", "").strip()
    filtro_accion = request.args.get("accion", "").strip()
    filtro_ip = request.args.get("ip", "").strip()

    auditorias = obtener_auditorias_admin(
        usuario=filtro_usuario or None,
        modulo=filtro_modulo or None,
        accion=filtro_accion or None,
        ip=filtro_ip or None,
    )

    return render_template(
        "admin/audit.html",
        auditorias=auditorias,
        filtro_usuario=filtro_usuario,
        filtro_modulo=filtro_modulo,
        filtro_accion=filtro_accion,
        filtro_ip=filtro_ip,
    )
