from flask import session, request
from app.models.audit_model import registrar_auditoria


def registrar_auditoria_segura(accion, modulo, descripcion=None,
                               usuario_id=None, usuario=None, rol=None, ip=None):
    """
    Registra una acción en la tabla TS_AUDITORIA_SISTEMA.
    Si no se pasan usuario_id/usuario/rol/ip, los obtiene desde session y request.
    Si ocurre cualquier error, solo lo imprime — nunca interrumpe el flujo principal.
    """
    try:
        uid = usuario_id if usuario_id is not None else session.get("usuario_id")
        usr = usuario if usuario is not None else (
            session.get("username") or session.get("nombres")
        )
        rol_val = rol if rol is not None else session.get("rol_nombre")

        if ip is None:
            ip = request.headers.get("X-Forwarded-For", request.remote_addr)
            if ip and "," in ip:
                ip = ip.split(",")[0].strip()

        registrar_auditoria(uid, usr, rol_val, accion, modulo, descripcion, ip)
    except Exception as e:
        print(f"audit_service error: {e}")
