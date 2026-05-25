def obtener_recargo_por_entrega(tipo_entrega_id):
    """
    1 = Delivery a distintas zonas -> no suma al total del sistema
    2 = Delivery local -> suma S/ 5.00
    3 = Recojo en tienda -> no suma
    """
    if int(tipo_entrega_id) == 2:
        return 5.00
    return 0.00


def calcular_total_checkout(subtotal, tipo_entrega_id):
    recargo = obtener_recargo_por_entrega(tipo_entrega_id)
    total = float(subtotal) + float(recargo)
    return recargo, total


def validar_tipo_entrega(tipo_entrega_id):
    tipos_validos = {"1", "2", "3"}
    return str(tipo_entrega_id) in tipos_validos