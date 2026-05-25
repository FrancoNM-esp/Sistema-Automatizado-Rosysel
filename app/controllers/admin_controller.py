import os
import uuid
from datetime import date, timedelta
from flask import render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from app.services.audit_service import registrar_auditoria_segura
from app.models.admin_model import (
    obtener_resumen_dashboard,
    obtener_usuarios,
    obtener_ventas,
    obtener_productos,
    obtener_ventas_recientes,
    obtener_ventas_por_mes,
    obtener_productos_por_categoria,
    insertar_producto,
    obtener_producto_por_id_admin,
    actualizar_producto_admin,
    actualizar_imagen_principal_producto,
    cambiar_estado_producto,
    obtener_detalle_venta_admin,
    obtener_detalle_productos_venta_admin,
    obtener_historial_cliente_admin,
    obtener_estados_venta,
    obtener_estados_pago,
    obtener_estados_envio,
    actualizar_estado_venta_admin,
    actualizar_estado_pago_admin,
    actualizar_estado_envio_admin,
    cambiar_estado_usuario,
    actualizar_datos_delivery_admin,
    obtener_usuario_detalle_admin,
    obtener_historial_usuario_admin,
    obtener_promociones,
    obtener_productos_para_promocion,
    insertar_promocion,
    cambiar_estado_promocion,
    eliminar_promocion,
    obtener_categorias_admin,
    obtener_lotes_producto,
    obtener_stock_total_producto,
    insertar_lote_producto,
    insertar_categoria,
    actualizar_categoria,
    eliminar_categoria
)

def mostrar_nuevo_producto():
    categorias = obtener_categorias_admin()
    return render_template("admin/products_create.html", categorias=categorias)

def agregar_lote_producto_admin(producto_id):
    cantidad = request.form.get("cantidad")
    precio_compra = request.form.get("precio_compra")
    fecha_vencimiento = request.form.get("fecha_vencimiento")

    if not cantidad or not precio_compra:
        return "Debe completar cantidad y precio de compra"

    resultado = insertar_lote_producto(
        producto_id,
        int(cantidad),
        float(precio_compra),
        fecha_vencimiento
    )

    if not resultado:
        return "No se pudo agregar el lote"

    return redirect(url_for("admin.editar_producto", producto_id=producto_id))


def ver_categorias_admin():
    categorias = obtener_categorias_admin()
    return render_template("admin/categories.html", categorias=categorias)


def crear_categoria_admin():
    nombre = request.form.get("nombre", "").strip()

    if not nombre:
        return "Debe ingresar el nombre de la categoría"

    insertar_categoria(nombre)
    return redirect(url_for("admin.categorias"))


def editar_categoria_admin(cat_id):
    nombre = request.form.get("nombre", "").strip()

    if not nombre:
        return "Debe ingresar el nombre de la categoría"

    actualizar_categoria(cat_id, nombre)
    return redirect(url_for("admin.categorias"))


def eliminar_categoria_admin(cat_id):
    eliminado = eliminar_categoria(cat_id)

    if not eliminado:
        return "No se puede eliminar una categoría que tiene productos asociados"

    return redirect(url_for("admin.categorias"))


def eliminar_promocion_admin(promocion_id):
    from flask import flash
    ok = eliminar_promocion(promocion_id)
    if ok:
        flash("Promoción eliminada correctamente.", "success")
    else:
        flash("No se pudo eliminar la promoción. Puede que no exista o tenga restricciones.", "warning")
    return redirect(url_for("admin.promociones"))


def apariencia_admin():
    return render_template("admin/apariencia.html")

#=======================================================================================

def dashboard_admin():
    data = obtener_resumen_dashboard()
    ventas_recientes = obtener_ventas_recientes()
    ventas_por_mes = obtener_ventas_por_mes()
    productos_por_categoria = obtener_productos_por_categoria()

    labels_meses = [item["mes"] for item in ventas_por_mes]
    data_ingresos = [float(item["totalIngresos"]) for item in ventas_por_mes]

    labels_categorias = [item["catNombre"] for item in productos_por_categoria]
    data_categorias = [int(item["total"]) for item in productos_por_categoria]

    return render_template(
        "admin/dashboard.html",
        data=data,
        ventas_recientes=ventas_recientes,
        labels_meses=labels_meses,
        data_ingresos=data_ingresos,
        labels_categorias=labels_categorias,
        data_categorias=data_categorias
    )


def ver_usuarios_admin():
    usuarios = obtener_usuarios()
    return render_template("admin/users.html", usuarios=usuarios)


def ver_ventas_admin():
    ventas = obtener_ventas()
    return render_template("admin/sales.html", ventas=ventas)


def ver_productos_admin():
    productos = obtener_productos()
    return render_template("admin/products.html", productos=productos)


UPLOAD_FOLDER = "app/static/img/products"


def crear_producto():
    nombre = request.form["nombre"]
    descripcion = request.form["descripcion"]
    precio = request.form["precio"]
    categoria = request.form["categoria"]

    archivo = request.files["imagen"]

    filename = f"{uuid.uuid4().hex}_{secure_filename(archivo.filename)}"

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    ruta = os.path.join(UPLOAD_FOLDER, filename)
    archivo.save(ruta)

    ruta_db = f"img/products/{filename}"

    resultado = insertar_producto(nombre, descripcion, precio, categoria, ruta_db)

    if not resultado:
        return "Error al guardar producto"

    registrar_auditoria_segura(
        accion="CREAR_PRODUCTO",
        modulo="Productos",
        descripcion=f"Producto creado: {nombre}. Precio: S/. {precio}",
    )

    return redirect(url_for("admin.productos"))

def mostrar_editar_producto(producto_id):
    producto = obtener_producto_por_id_admin(producto_id)

    if not producto:
        return "Producto no encontrado"

    categorias = obtener_categorias_admin()
    lotes = obtener_lotes_producto(producto_id)
    stock_total = obtener_stock_total_producto(producto_id)

    return render_template(
        "admin/products_edit.html",
        producto=producto,
        categorias=categorias,
        lotes=lotes,
        stock_total=stock_total
    )

def guardar_editar_producto(producto_id):
    producto = obtener_producto_por_id_admin(producto_id)

    if not producto:
        return "Producto no encontrado"

    nombre = request.form["nombre"]
    descripcion = request.form["descripcion"]
    precio = request.form["precio"]
    categoria = request.form["categoria"]

    actualizado = actualizar_producto_admin(
        producto_id,
        nombre,
        descripcion,
        precio,
        categoria
    )

    archivo = request.files.get("imagen")

    if archivo and archivo.filename != "":
        filename = f"{uuid.uuid4().hex}_{secure_filename(archivo.filename)}"
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        
        ruta = os.path.join(UPLOAD_FOLDER, filename)
        archivo.save(ruta)

        ruta_db = f"img/products/{filename}"
        actualizar_imagen_principal_producto(producto_id, ruta_db)

    if not actualizado:
        return "Error al actualizar producto"

    registrar_auditoria_segura(
        accion="EDITAR_PRODUCTO",
        modulo="Productos",
        descripcion=f"Producto #{producto_id} editado: {nombre}. Precio: S/. {precio}",
    )

    return redirect(url_for("admin.productos"))

def cambiar_estado_producto_admin(producto_id):
    producto = obtener_producto_por_id_admin(producto_id)

    if not producto:
        return "Producto no encontrado"

    estado_actual = int(producto["estadoProductoID"])

    if estado_actual == 1:
        nuevo_estado = 2
    else:
        nuevo_estado = 1

    cambiado = cambiar_estado_producto(producto_id, nuevo_estado)

    if not cambiado:
        return "No se pudo cambiar el estado del producto"

    accion_desc = "activado" if nuevo_estado == 1 else "desactivado"
    registrar_auditoria_segura(
        accion="CAMBIAR_ESTADO_PRODUCTO",
        modulo="Productos",
        descripcion=f"Producto #{producto_id} {accion_desc}",
    )

    return redirect(url_for("admin.productos"))

def ver_detalle_venta_admin(venta_id):
    venta = obtener_detalle_venta_admin(venta_id)

    if not venta:
        return "Venta no encontrada"

    productos = obtener_detalle_productos_venta_admin(venta_id)
    historial_cliente = obtener_historial_cliente_admin(venta["usuarioID"])

    estados_venta = obtener_estados_venta()
    estados_pago = obtener_estados_pago()
    estados_envio = obtener_estados_envio()

    return render_template(
        "admin/sale_detail.html",
        venta=venta,
        productos=productos,
        historial_cliente=historial_cliente,
        estados_venta=estados_venta,
        estados_pago=estados_pago,
        estados_envio=estados_envio
    )

def cambiar_estado_venta_controller(venta_id):
    estado_venta_id = request.form.get("estado_venta_id")

    actualizado = actualizar_estado_venta_admin(venta_id, estado_venta_id)

    if not actualizado:
        return "No se pudo actualizar el estado de venta"

    return redirect(url_for("admin.detalle_venta", venta_id=venta_id))


def cambiar_estado_pago_controller(venta_id):
    estado_pago_id = request.form.get("estado_pago_id")

    actualizado = actualizar_estado_pago_admin(venta_id, estado_pago_id)

    if not actualizado:
        return "No se pudo actualizar el estado de pago"

    return redirect(url_for("admin.detalle_venta", venta_id=venta_id))


def cambiar_estado_envio_controller(venta_id):
    estado_envio_id = request.form.get("estado_envio_id")

    actualizado = actualizar_estado_envio_admin(venta_id, estado_envio_id)

    if not actualizado:
        return "No se pudo actualizar el estado de envío"

    return redirect(url_for("admin.detalle_venta", venta_id=venta_id))

def cambiar_estado_usuario_admin(usuario_id):
    usuarios = obtener_usuarios()

    usuario_encontrado = None
    for usuario in usuarios:
        if int(usuario["usuID"]) == int(usuario_id):
            usuario_encontrado = usuario
            break

    if not usuario_encontrado:
        return "Usuario no encontrado"

    estado_actual = usuario_encontrado["esuEstado"]

    if estado_actual == "Activo":
        nuevo_estado_id = 2
    else:
        nuevo_estado_id = 1

    actualizado = cambiar_estado_usuario(usuario_id, nuevo_estado_id)

    if not actualizado:
        return "No se pudo cambiar el estado del usuario"

    accion_desc = "activado" if nuevo_estado_id == 1 else "desactivado"
    registrar_auditoria_segura(
        accion="CAMBIAR_ESTADO_USUARIO",
        modulo="Usuarios",
        descripcion=f"Usuario #{usuario_id} ({estado_actual}) → {accion_desc} por el administrador",
    )

    return redirect(url_for("admin.usuarios"))

UPLOAD_DELIVERY_FOLDER = "app/static/uploads/evidencias_envio"


def actualizar_delivery_admin_controller(venta_id):
    direccion = request.form.get("direccion", "").strip()
    referencia = request.form.get("referencia", "").strip()
    agencia_recojo = request.form.get("agencia_recojo", "").strip()
    codigo_rastreo = request.form.get("codigo_rastreo", "").strip()
    codigo_recojo = request.form.get("codigo_recojo", "").strip()
    mensaje_vendedor = request.form.get("mensaje_vendedor", "").strip()

    archivo = request.files.get("imagen_evidencia")
    ruta_db = None

    if archivo and archivo.filename != "":
        filename = f"{uuid.uuid4().hex}_{secure_filename(archivo.filename)}"
        os.makedirs(UPLOAD_DELIVERY_FOLDER, exist_ok=True)

        ruta = os.path.join(UPLOAD_DELIVERY_FOLDER, filename)
        archivo.save(ruta)

        ruta_db = f"uploads/evidencias_envio/{filename}"

    actualizado = actualizar_datos_delivery_admin(
        venta_id=venta_id,
        direccion=direccion if direccion else None,
        referencia=referencia if referencia else None,
        agencia_recojo=agencia_recojo if agencia_recojo else None,
        codigo_rastreo=codigo_rastreo if codigo_rastreo else None,
        codigo_recojo=codigo_recojo if codigo_recojo else None,
        mensaje_vendedor=mensaje_vendedor if mensaje_vendedor else None,
        imagen_evidencia=ruta_db
    )

    if not actualizado:
        return "No se pudo actualizar la información de delivery"

    return redirect(url_for("admin.detalle_venta", venta_id=venta_id))

def ver_detalle_usuario_admin(usuario_id):
    usuario = obtener_usuario_detalle_admin(usuario_id)

    if not usuario:
        return "Usuario no encontrado"

    historial = obtener_historial_usuario_admin(usuario_id)

    return render_template(
        "admin/user_detail.html",
        usuario=usuario,
        historial=historial
    )

def ver_promociones_admin():
    promociones = obtener_promociones()
    productos = obtener_productos_para_promocion()

    return render_template(
        "admin/promotions.html",
        promociones=promociones,
        productos=productos
    )


def crear_promocion_admin():
    producto_id = request.form.get("producto_id")
    nombre = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    porcentaje = request.form.get("porcentaje")

    fecha_inicio = request.form.get("fecha_inicio") or date.today()
    fecha_fin = request.form.get("fecha_fin") or (date.today() + timedelta(days=10))

    resultado = insertar_promocion(
        producto_id,
        nombre,
        porcentaje,
        fecha_inicio,
        fecha_fin,
        descripcion
    )

    if not resultado:
        return "No se pudo crear la promoción"

    return redirect(url_for("admin.promociones"))


def cambiar_estado_promocion_admin(promocion_id, estado_actual):
    nuevo_estado = 2 if int(estado_actual) == 1 else 1

    actualizado = cambiar_estado_promocion(promocion_id, nuevo_estado)

    if not actualizado:
        return "No se pudo cambiar el estado de la promoción"

    return redirect(url_for("admin.promociones"))